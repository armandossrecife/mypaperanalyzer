import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.auth_routes import router
from app.db.database import Base, get_db
from app.db.models import User
from app.core.security import get_password_hash, verify_password
from app.services.user_service import change_password


class PasswordChangeTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine, expire_on_commit=False)
        with self.Session() as db:
            db.add_all([User(name='A', email='a@example.com', password_hash=get_password_hash('oldpassword')),
                        User(name='B', email='b@example.com', password_hash=get_password_hash('otherpassword'))])
            db.commit()
        app = FastAPI()
        app.include_router(router, prefix='/api')
        def override_db():
            with self.Session() as db:
                yield db
        app.dependency_overrides[get_db] = override_db
        self.client = TestClient(app)
        login = self.client.post('/api/auth/login', data={'username': 'a@example.com', 'password': 'oldpassword'})
        self.headers = {'Authorization': 'Bearer ' + login.json()['access_token']}

    def tearDown(self):
        self.client.close()
        self.engine.dispose()

    def post(self, current='oldpassword', new='newpassword', headers=None):
        return self.client.post('/api/auth/change-password', headers=self.headers if headers is None else headers,
                                json={'current_password': current, 'new_password': new})

    def test_success_changes_only_authenticated_user(self):
        self.assertEqual(self.post().status_code, 200)
        for password, status in [('oldpassword', 401), ('newpassword', 200)]:
            self.assertEqual(self.client.post('/api/auth/login', data={'username': 'a@example.com', 'password': password}).status_code, status)
        with self.Session() as db:
            self.assertTrue(verify_password('otherpassword', db.query(User).filter_by(email='b@example.com').one().password_hash))

    def test_errors_and_utf8_limit(self):
        self.assertEqual(self.post(current='wrong').status_code, 400)
        self.assertEqual(self.post(headers={}).status_code, 401)
        self.assertEqual(self.post(headers={'Authorization': 'Bearer invalid'}).status_code, 401)
        self.assertEqual(self.post(new='short').status_code, 422)
        self.assertEqual(self.post(new='é' * 37).status_code, 422)
        self.assertEqual(self.post(new='é' * 36).status_code, 200)

    def test_rollback_preserves_old_password(self):
        with self.Session() as db:
            user = db.query(User).filter_by(email='a@example.com').one()
            with patch.object(db, 'commit', side_effect=RuntimeError('failure')):
                with self.assertRaises(RuntimeError):
                    change_password(db, user, 'oldpassword', 'newpassword')
        with self.Session() as db:
            self.assertTrue(verify_password('oldpassword', db.query(User).filter_by(email='a@example.com').one().password_hash))


if __name__ == '__main__':
    unittest.main()
