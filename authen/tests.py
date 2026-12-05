from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User


class AuthenTests(TestCase):

    def test_register_creates_user(self):
        self.client.post(reverse('authen:register'), {
            'username': 'newuser',
            'email': 'new@test.com',
            'password1': 'StrongPass#2026',
            'password2': 'StrongPass#2026',
        })
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_login_and_logout(self):
        User.objects.create_user('sam', 'sam@test.com', 'pass12345')
        self.client.post(reverse('authen:login'), {'username': 'sam', 'password': 'pass12345'})
        self.assertIn('_auth_user_id', self.client.session)
        self.client.get(reverse('authen:logout'))
        self.assertNotIn('_auth_user_id', self.client.session)
