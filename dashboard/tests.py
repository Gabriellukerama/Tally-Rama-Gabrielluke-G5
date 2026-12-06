from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from accounts.models import CustomUser
from products.models import Category, Product
from sales.services import create_sale


class DashboardTests(TestCase):
    def setUp(self):
        self.owner = CustomUser.objects.create_user(
            username="owner1", password="Pass-12345-x", role=CustomUser.Role.OWNER)
        self.cashier = CustomUser.objects.create_user(
            username="cashier1", password="Pass-12345-x", role=CustomUser.Role.CASHIER)
        category = Category.objects.create(name="Drinks")
        self.milk = Product.objects.create(
            name="Milk", category=category, price=Decimal("100.00"),
            quantity=50, created_by=self.owner)
        create_sale(self.cashier, [(self.milk, 2)], Decimal("500"))

    def test_owner_dashboard_shows_totals(self):
        self.client.force_login(self.owner)
        response = self.client.get(reverse("owner_dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_sales"], Decimal("200.00"))
        self.assertEqual(response.context["transaction_count"], 1)

    def test_cashier_dashboard_shows_own_sales(self):
        self.client.force_login(self.cashier)
        response = self.client.get(reverse("cashier_dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["recent_sales"]), 1)

    def test_cashier_blocked_from_owner_dashboard(self):
        self.client.force_login(self.cashier)
        response = self.client.get(reverse("owner_dashboard"))
        self.assertEqual(response.status_code, 403)

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("owner_dashboard"))
        self.assertEqual(response.status_code, 302)