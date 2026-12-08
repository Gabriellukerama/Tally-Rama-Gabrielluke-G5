from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from accounts.models import CustomUser
from products.models import Category, Product
from .services import create_sale


class HistoryTests(TestCase):
    def setUp(self):
        self.owner = CustomUser.objects.create_user(
            username="owner1", password="Pass-12345-x", role=CustomUser.Role.OWNER)
        self.cashier = CustomUser.objects.create_user(
            username="cashier1", password="Pass-12345-x", role=CustomUser.Role.CASHIER)
        self.cashier2 = CustomUser.objects.create_user(
            username="cashier2", password="Pass-12345-x", role=CustomUser.Role.CASHIER)
        category = Category.objects.create(name="Drinks")
        self.milk = Product.objects.create(
            name="Milk", category=category, price=Decimal("100.00"),
            quantity=50, created_by=self.owner)
        self.sale1 = create_sale(self.cashier, [(self.milk, 2)], Decimal("500"))
        self.sale2 = create_sale(self.cashier2, [(self.milk, 1)], Decimal("100"))

    def test_history_requires_login(self):
        response = self.client.get(reverse("sale_history"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response["Location"])

    def test_cashier_sees_only_own_sales(self):
        self.client.force_login(self.cashier)
        response = self.client.get(reverse("sale_history"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["sales"]), [self.sale1])

    def test_owner_sees_all_sales(self):
        self.client.force_login(self.owner)
        response = self.client.get(reverse("sale_history"))
        self.assertEqual(len(response.context["sales"]), 2)

    def test_owner_totals_are_correct(self):
        self.client.force_login(self.owner)
        response = self.client.get(reverse("sale_history"))
        self.assertEqual(response.context["overall_total"], Decimal("300.00"))
        self.assertEqual(response.context["overall_count"], 2)
        self.assertEqual(response.context["items_sold"], 3)

    def test_cashier_totals_only_count_own_sales(self):
        self.client.force_login(self.cashier)
        response = self.client.get(reverse("sale_history"))
        self.assertEqual(response.context["overall_total"], Decimal("200.00"))
        self.assertEqual(response.context["overall_count"], 1)

    def test_by_cashier_table_is_owner_only(self):
        self.client.force_login(self.owner)
        owner_response = self.client.get(reverse("sale_history"))
        self.assertEqual(len(owner_response.context["by_cashier"]), 2)
        self.client.force_login(self.cashier)
        cashier_response = self.client.get(reverse("sale_history"))
        self.assertNotIn("by_cashier", cashier_response.context)