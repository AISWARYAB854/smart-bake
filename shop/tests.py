from decimal import Decimal

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from .models import Cake


class CatalogueTests(TestCase):
    def test_catalogue_only_displays_available_cakes(self):
        Cake.objects.create(name="Chocolate celebration", description="Rich cocoa", price=Decimal("850.00"))
        Cake.objects.create(name="Hidden cake", price=Decimal("500.00"), available=False)
        response = self.client.get(reverse("cake_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Chocolate celebration")
        self.assertContains(response, "850.00")
        self.assertNotContains(response, "Hidden cake")

    def test_search_filters_by_name(self):
        Cake.objects.create(name="Chocolate", price=Decimal("850.00"))
        Cake.objects.create(name="Vanilla", price=Decimal("650.00"))
        response = self.client.get(reverse("cake_list"), {"q": "choco"})
        self.assertContains(response, "Chocolate")
        self.assertNotContains(response, "Vanilla")

    def test_empty_search_is_helpful_and_escaped(self):
        response = self.client.get(reverse("cake_list"), {"q": "<script>alert(1)</script>"})
        self.assertContains(response, "No cakes found")
        self.assertNotContains(response, "<script>")

    def test_uploaded_image_is_rendered(self):
        Cake.objects.create(name="Berry", price=Decimal("700.00"), image="cakes/berry.jpg")
        response = self.client.get(reverse("cake_list"))
        self.assertContains(response, '/media/cakes/berry.jpg')

    def test_admin_requires_login(self):
        response = self.client.get(reverse("admin:shop_cake_changelist"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/admin/login/", response.url)


class BakeryAdminTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_superuser("admin_test", password="test-password")
        self.client.force_login(user)
        self.cake = Cake.objects.create(name="Demo cake", price=Decimal("600.00"))

    def test_dashboard_shows_catalogue_counts(self):
        response = self.client.get(reverse("admin:index"))
        self.assertContains(response, "Photos to add")
        self.assertEqual(response.context["cake_stats"], {"total": 1, "available": 1, "missing_photos": 1})
        self.assertEqual(response.context["photo_completion"], 0)

    def test_dashboard_photo_completion_uses_saved_photos(self):
        Cake.objects.create(name="Photo cake", price=Decimal("700.00"), image="cakes/demo.jpg")
        response = self.client.get(reverse("admin:index"))
        self.assertEqual(response.context["photo_completion"], 50)

    def test_dashboard_hides_catalogue_from_staff_without_permission(self):
        user = get_user_model().objects.create_user("limited_staff", is_staff=True)
        self.client.force_login(user)
        response = self.client.get(reverse("admin:index"))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Your cake collection")
        self.assertNotContains(response, "Photos to add")

    def test_cake_management_pages_render_without_photo(self):
        for url in [reverse("admin:shop_cake_changelist"), reverse("admin:shop_cake_add"), reverse("admin:shop_cake_change", args=[self.cake.pk])]:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertContains(response, "No photo")
                self.assertContains(response, "css/admin.css")
