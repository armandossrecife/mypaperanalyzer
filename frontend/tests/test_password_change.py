import unittest
from unittest.mock import patch, Mock
import requests
from app import app


class PasswordFormTests(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True, SECRET_KEY='test-key')
        self.client = app.test_client()
        with self.client.session_transaction() as session:
            session['access_token'] = 'token'
        self.client.get('/change-password')
        with self.client.session_transaction() as session:
            self.csrf = session['password_csrf']

    def send(self, **values):
        data = {'csrf_token': self.csrf, 'current_password': 'oldpassword',
                'new_password': 'newpassword', 'confirm_password': 'newpassword'}
        data.update(values)
        return self.client.post('/change-password', data=data, follow_redirects=True)

    @patch('app.api_client.change_password')
    def test_csrf_and_confirmation(self, api):
        self.assertIn('inválido', self.send(csrf_token='bad').get_data(as_text=True))
        with self.client.session_transaction() as session:
            self.csrf = session['password_csrf']
        self.assertIn('não coincidem', self.send(confirm_password='different').get_data(as_text=True))
        api.assert_not_called()

    @patch('app.api_client.change_password')
    def test_success_and_network_failure(self, api):
        api.side_effect = requests.ConnectionError()
        self.assertIn('comunicar', self.send().get_data(as_text=True))
        with self.client.session_transaction() as session:
            self.csrf = session['password_csrf']
        api.side_effect = None
        api.return_value = Mock(status_code=200)
        self.assertIn('Senha alterada com sucesso', self.send().get_data(as_text=True))
        with self.client.session_transaction() as session:
            self.assertNotIn('access_token', session)

    def test_unauthenticated_redirect(self):
        with self.client.session_transaction() as session:
            session.clear()
        self.assertEqual(self.client.get('/change-password').status_code, 302)


if __name__ == '__main__':
    unittest.main()
