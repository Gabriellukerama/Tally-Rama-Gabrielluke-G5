from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from accounts.models import CustomUser
from products.models import Category, Product
from .models import Sale, SaleItem


class SalesTestBase(TestCase):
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
            quantity=30, created_by=self.owner)

    def make_sale(self, user, qty=2, cash="500"):
        self.client.force_login(user)
        return self.client.post(reverse("sale_new"), {
            f"qty_{self.milk.pk}": qty, "cash_received": cash})


class SaleCreateTests(SalesTestBase):
    def test_valid_sale_saved_with_correct_change_and_stock(self):
        response = self.make_sale(self.cashier, qty=2, cash="500")
        sale = Sale.objects.get()
        self.assertRedirects(response, reverse("sale_detail", args=[sale.pk]))
        self.assertEqual(sale.total, Decimal("200.00"))
        self.assertEqual(sale.change, Decimal("300.00"))
        self.assertEqual(sale.cashier, self.cashier)
        self.assertEqual(SaleItem.objects.count(), 1)
        self.milk.refresh_from_db()
        self.assertEqual(self.milk.quantity, 28)

    def test_cash_less_than_total_rejected(self):
        self.make_sale(self.cashier, qty=2, cash="100")
        self.assertEqual(Sale.objects.count(), 0)
        self.milk.refresh_from_db()
        self.assertEqual(self.milk.quantity, 30)

    def test_quantity_above_stock_rejected(self):
        self.make_sale(self.cashier, qty=31, cash="99999")
        self.assertEqual(Sale.objects.count(), 0)
        self.milk.refresh_from_db()
        self.assertEqual(self.milk.quantity, 30)

    def test_empty_sale_rejected(self):
        self.make_sale(self.cashier, qty=0, cash="500")
        self.assertEqual(Sale.objects.count(), 0)

    def test_negative_quantity_rejected(self):
        self.make_sale(self.cashier, qty=-1, cash="500")
        self.assertEqual(Sale.objects.count(), 0)


class SaleAccessTests(SalesTestBase):
    def test_register_requires_login(self):
        response = self.client.get(reverse("sale_new"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response["Location"])

    def test_sale_detail_requires_login(self):
        self.make_sale(self.cashier)
        sale = Sale.objects.get()
        self.client.logout()
        response = self.client.get(reverse("sale_detail", args=[sale.pk]))
        self.assertEqual(response.status_code, 302)

    def test_cashier_cannot_view_another_cashiers_sale(self):
        self.make_sale(self.cashier)
        sale = Sale.objects.get()
        self.client.force_login(self.cashier2)
        response = self.client.get(reverse("sale_detail", args=[sale.pk]))
        self.assertEqual(response.status_code, 404)

    def test_owner_can_view_any_sale(self):
        self.make_sale(self.cashier)
        sale = Sale.objects.get()
        self.client.force_login(self.owner)
        response = self.client.get(reverse("sale_detail", args=[sale.pk]))
        self.assertEqual(response.status_code, 200)

    def test_missing_sale_returns_404(self):
        self.client.force_login(self.owner)
        response = self.client.get(reverse("sale_detail", args=[9999]))
        self.assertEqual(response.status_code, 404)

    def test_sold_product_cannot_be_deleted(self):
        self.make_sale(self.cashier)
        self.client.force_login(self.owner)
        self.client.post(reverse("product_delete", args=[self.milk.pk]))
        self.assertTrue(Product.objects.filter(pk=self.milk.pk).exists())