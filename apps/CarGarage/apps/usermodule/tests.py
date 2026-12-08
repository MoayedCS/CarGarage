from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class UserViewsTests(TestCase):
    def test_register_creates_user_and_shows_success_message(self):
        response = self.client.post(reverse('register'), {
            'username': 'new-user',
            'password1': 'Safe-password-123!',
            'password2': 'Safe-password-123!',
        }, follow=True)
        self.assertTrue(get_user_model().objects.filter(username='new-user').exists())
        self.assertContains(response, 'Registration successful.')
        self.assertTemplateUsed(response, 'usermodule/login.html')
        self.assertTemplateUsed(response, 'layouts/base.html')

    def test_invalid_registration_preserves_values_and_shows_field_errors(self):
        response = self.client.post(reverse('register'), {
            'username': 'invalid-user',
            'password1': 'short',
            'password2': 'different',
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['form']['username'].value(), 'invalid-user')
        self.assertTrue(response.context['form'].errors)

    def test_login_success_and_failure_messages(self):
        get_user_model().objects.create_user(
            username='existing-user', password='Safe-password-123!'
        )
        response = self.client.post(reverse('login'), {
            'username': 'existing-user',
            'password': 'Safe-password-123!',
        }, follow=True)
        self.assertRedirects(response, '/cars/list/')
        self.assertContains(response, 'Welcome, existing-user!')

        self.client.logout()
        response = self.client.post(reverse('login'), {
            'username': 'existing-user',
            'password': 'incorrect-password',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid username or password.')

    def test_logout_redirects_and_shows_message(self):
        user = get_user_model().objects.create_user(
            username='logout-user', password='Safe-password-123!'
        )
        self.client.force_login(user)
        response = self.client.get(reverse('logout'), follow=True)
        self.assertRedirects(response, reverse('login'))
        self.assertContains(response, 'You have been logged out.')

    def test_auth_templates_extend_the_shared_layout(self):
        for route_name, template_name in (
            ('register', 'usermodule/register.html'),
            ('login', 'usermodule/login.html'),
        ):
            with self.subTest(route=route_name):
                response = self.client.get(reverse(route_name))
                self.assertEqual(response.status_code, 200)
                self.assertTemplateUsed(response, template_name)
                self.assertTemplateUsed(response, 'layouts/base.html')

    def test_signed_out_navigation_shows_login_and_register(self):
        response = self.client.get(reverse('login'))
        self.assertContains(response, 'href="/users/login/"')
        self.assertContains(response, 'href="/users/register/"')
