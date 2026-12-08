import tempfile
from io import BytesIO

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .models import Branch, Car


class CarViewsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username='garage-user', password='test-password-123'
        )
        cls.branch = Branch.objects.create(city='Riyadh')
        cls.cheap_match = Car.objects.create(
            model_name='Touring', brand='Toyota', branch=cls.branch,
            daily_price=150, year=2021,
        )
        cls.expensive = Car.objects.create(
            model_name='Camry', brand='Honda', branch=cls.branch,
            daily_price=200, year=2020,
        )
        cls.older_toyota = Car.objects.create(
            model_name='Corolla', brand='Toyota', branch=cls.branch,
            daily_price=100, year=2019,
        )

    def setUp(self):
        self.client.force_login(self.user)

    def test_part_c_routes_render_their_templates(self):
        cases = (
            ('cars_list', 'carmodule/cars_list.html'),
            ('cheap_cars', 'carmodule/cheap_cars.html'),
            ('search_cars', 'carmodule/search2_cars.html'),
            ('sorted_cars', 'carmodule/sorted_cars.html'),
            ('stats', 'carmodule/stats.html'),
            ('branches_list', 'carmodule/branches_list.html'),
        )
        for route_name, template_name in cases:
            with self.subTest(route=route_name):
                response = self.client.get(reverse(route_name))
                self.assertEqual(response.status_code, 200)
                self.assertTemplateUsed(response, template_name)
                self.assertTemplateUsed(response, 'layouts/base.html')

    def test_part_d_and_search_pages_return_success(self):
        cases = (
            ('add_car', 'carmodule/add_car.html'),
            ('edit_car', 'carmodule/edit_car.html', [self.cheap_match.pk]),
            ('delete_car', 'carmodule/car_confirm_delete.html', [self.cheap_match.pk]),
            ('car_search', 'carmodule/car_search.html'),
        )
        for case in cases:
            route_name, template_name, *args = case
            with self.subTest(route=route_name):
                response = self.client.get(reverse(route_name, args=args[0] if args else None))
                self.assertEqual(response.status_code, 200)
                self.assertTemplateUsed(response, template_name)
                self.assertTemplateUsed(response, 'layouts/base.html')

    def test_part_c_query_results(self):
        response = self.client.get(reverse('cheap_cars'))
        self.assertSetEqual(
            set(response.context['cars'].values_list('pk', flat=True)),
            {self.cheap_match.pk, self.older_toyota.pk},
        )

        response = self.client.get(reverse('search_cars'))
        self.assertEqual(list(response.context['cars']), [self.cheap_match])

        response = self.client.get(reverse('sorted_cars'))
        self.assertEqual(list(response.context['cars']), [
            self.expensive, self.cheap_match, self.older_toyota,
        ])

        response = self.client.get(reverse('stats'))
        self.assertEqual(response.context['total_cars'], 3)
        self.assertEqual(response.context['total_daily_price'], 450)
        self.assertEqual(response.context['average_daily_price'], 150)
        self.assertEqual(response.context['highest_daily_price'], 200)
        self.assertEqual(response.context['lowest_daily_price'], 100)

        response = self.client.get(reverse('branches_list'))
        self.assertEqual(response.context['branches'][0].car_count, 3)

    def test_part_c_and_d_routes_require_login(self):
        self.client.logout()
        paths = (
            reverse('cars_list'), reverse('cheap_cars'), reverse('search_cars'),
            reverse('sorted_cars'), reverse('stats'), reverse('branches_list'),
            reverse('add_car'), reverse('edit_car', args=[self.cheap_match.pk]),
            reverse('delete_car', args=[self.cheap_match.pk]),
        )
        for path in paths:
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 302)
                self.assertTrue(response.url.startswith('/users/login/'))

    def test_add_car_upload_and_success_message(self):
        image_data = BytesIO()
        Image.new('RGB', (1, 1), color='blue').save(image_data, format='PNG')
        upload = SimpleUploadedFile(
            'car.png', image_data.getvalue(), content_type='image/png'
        )
        with tempfile.TemporaryDirectory() as media_dir:
            with override_settings(MEDIA_ROOT=media_dir):
                response = self.client.post(reverse('add_car'), {
                    'model_name': 'New model',
                    'brand': 'New brand',
                    'branch': self.branch.pk,
                    'daily_price': '125.50',
                    'year': '2025',
                    'image': upload,
                }, follow=True)
                created = Car.objects.get(model_name='New model')
                self.assertTrue(created.image)
                self.assertTrue(created.image.storage.exists(created.image.name))
                self.assertContains(response, 'Car added successfully.')
                self.assertTemplateUsed(response, 'carmodule/cars_list.html')

    def test_invalid_car_form_preserves_user_input(self):
        response = self.client.post(reverse('add_car'), {
            'model_name': 'Input to keep',
            'brand': 'Example',
            'branch': self.branch.pk,
            'daily_price': 'not-a-price',
            'year': '2024',
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['form']['model_name'].value(), 'Input to keep')
        self.assertTrue(response.context['form']['daily_price'].errors)
        self.assertContains(response, 'Input to keep')

    def test_invalid_edit_form_preserves_user_input(self):
        response = self.client.post(reverse('edit_car', args=[self.expensive.pk]), {
            'model_name': 'Keep this edit input',
            'brand': 'Example',
            'branch': self.branch.pk,
            'daily_price': 'invalid',
            'year': '2024',
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.context['form']['model_name'].value(), 'Keep this edit input'
        )
        self.assertTrue(response.context['form']['daily_price'].errors)
        self.assertContains(response, 'Keep this edit input')

    def test_edit_updates_existing_car_and_delete_requires_confirmation(self):
        response = self.client.post(reverse('edit_car', args=[self.expensive.pk]), {
            'model_name': 'Updated model',
            'brand': self.expensive.brand,
            'branch': self.branch.pk,
            'daily_price': '175',
            'year': '2022',
        }, follow=True)
        self.assertEqual(Car.objects.count(), 3)
        self.assertEqual(Car.objects.get(pk=self.expensive.pk).model_name, 'Updated model')
        self.assertContains(response, 'Car updated successfully.')

        delete_url = reverse('delete_car', args=[self.expensive.pk])
        self.assertEqual(self.client.get(delete_url).status_code, 200)
        self.assertEqual(self.client.post(delete_url).status_code, 302)
        self.assertFalse(Car.objects.filter(pk=self.expensive.pk).exists())
        self.assertContains(self.client.get(reverse('cars_list')), 'Car deleted successfully.')

    def test_search_filters_selected_fields_case_insensitively(self):
        response = self.client.post(reverse('car_search'), {
            'keyword': 'tOy',
            'search_model': '',
            'search_brand': 'on',
        })
        self.assertEqual(response.status_code, 200)
        self.assertSetEqual(
            set(response.context['cars'].values_list('pk', flat=True)),
            {self.cheap_match.pk, self.older_toyota.pk},
        )

        response = self.client.post(reverse('car_search'), {
            'keyword': 'TOUR',
            'search_model': 'on',
            'search_brand': '',
        })
        self.assertEqual(list(response.context['cars']), [self.cheap_match])

    def test_search_form_rejects_posts_without_csrf_token(self):
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.user)
        response = csrf_client.post(reverse('car_search'), {'keyword': 'toyota'})
        self.assertEqual(response.status_code, 403)

    def test_root_redirect_and_signed_in_navigation(self):
        response = self.client.get('/')
        self.assertRedirects(response, reverse('cars_list'), fetch_redirect_response=False)
        response = self.client.get(reverse('cars_list'))
        self.assertContains(response, 'garage-user')
        self.assertContains(response, 'href="/users/logout/"')
