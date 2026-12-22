import os
import unittest
from uuid import uuid4

from app import create_app
from models import User, db


class AuthenticationFlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app({"TESTING": True, "WTF_CSRF_ENABLED": False})
        with cls.app.app_context():
            db.create_all()

    def setUp(self):
        self.client = self.app.test_client()
        self.email = f"test-{uuid4().hex[:10]}@example.com"
        self.password = "SecurePass9!"

    def tearDown(self):
        with self.app.app_context():
            user = db.session.scalar(db.select(User).where(User.email == self.email))
            if user:
                db.session.delete(user)
                db.session.commit()

    def test_public_pages_load(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.get("/register").status_code, 200)
        self.assertEqual(self.client.get("/forgot-password").status_code, 200)

    def test_registration_persists_hashed_user(self):
        response = self.client.post("/register", data={"full_name": "Test User", "email": self.email, "password": self.password, "confirm_password": self.password, "terms": "y"}, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        with self.app.app_context():
            user = db.session.scalar(db.select(User).where(User.email == self.email))
            self.assertIsNotNone(user)
            self.assertNotEqual(user.password_hash, self.password)
            self.assertTrue(user.check_password(self.password))

    def test_duplicate_email_is_rejected(self):
        self._register()
        response = self.client.post("/register", data={"full_name": "Another User", "email": self.email, "password": self.password, "confirm_password": self.password, "terms": "y"})
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"already exists", response.data)

    def test_login_dashboard_refresh_logout_and_protection(self):
        self._register()
        response = self.client.post("/", data={"email": self.email, "password": self.password}, follow_redirects=False)
        self.assertEqual(response.status_code, 302)
        dashboard = self.client.get("/dashboard")
        self.assertEqual(dashboard.status_code, 200)
        self.assertIn(b"Test", dashboard.data)
        self.assertEqual(self.client.get("/dashboard").status_code, 200)
        self.assertEqual(self.client.post("/logout").status_code, 302)
        self.assertEqual(self.client.get("/dashboard").status_code, 302)

    def test_invalid_login_is_rejected(self):
        self._register()
        response = self.client.post("/", data={"email": self.email, "password": "WrongPass9!"})
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Invalid email or password", response.data)

    def test_weak_password_is_rejected(self):
        response = self.client.post("/register", data={"full_name": "Weak User", "email": self.email, "password": "weak", "confirm_password": "weak", "terms": "y"})
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Password must include", response.data)

    def _register(self):
        response = self.client.post("/register", data={"full_name": "Test User", "email": self.email, "password": self.password, "confirm_password": self.password, "terms": "y"})
        self.assertEqual(response.status_code, 302)


if __name__ == "__main__":
    unittest.main()
