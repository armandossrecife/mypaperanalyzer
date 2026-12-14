import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHECK = ROOT / 'scripts' / 'verificar_ambiente.py'


class StartupCheckTests(unittest.TestCase):
    def run_check(self, database, key='test-key'):
        env = os.environ.copy()
        env.update(DATABASE_URL=database, OPENAI_API_KEY=key)
        return subprocess.run([sys.executable, str(CHECK), 'backend'], cwd=ROOT / 'backend', env=env, capture_output=True, text=True)

    def test_existing_and_missing_database(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'test.db'
            url = 'sqlite:///' + str(path)
            result = self.run_check(url)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(path.exists())
            with sqlite3.connect(path) as conn:
                conn.execute('CREATE TABLE example (id INTEGER)')
            result = self.run_check(url)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('integridade', result.stdout)

    def test_invalid_database_missing_key_and_unsupported_url(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'invalid.db'
            path.write_bytes(b'not a database')
            self.assertNotEqual(self.run_check('sqlite:///' + str(path)).returncode, 0)
            self.assertNotEqual(self.run_check('sqlite:///' + str(path), key='').returncode, 0)
            result = self.run_check('postgresql://user:secret@localhost/db')
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn('secret', result.stderr)
            self.assertNotEqual(self.run_check('sqlite:///' + directory + '/missing/test.db').returncode, 0)


if __name__ == '__main__':
    unittest.main()
