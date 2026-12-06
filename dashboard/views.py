from decimal import Decimal

from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Count, Sum
from django.shortcuts import redirect
from django.utils import timezone
from django.views import View
from django.views.generic import TemplateView

from accounts.models import CustomUser
from products.models import Product
from sales.models import Sale


class DashboardRedirectView(LoginRequiredMixin, View):
    """Send each user to the dashboard for their role."""

    def get(self, request):
        if request.user.role == CustomUser.Role.OWNER:
            return redirect("owner_dashboard")
        return redirect("cashier_dashboard")


class OwnerDashboardView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = "dashboard/owner.html"

    def test_func(self):
        return self.request.user.role == CustomUser.Role.OWNER

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        zero = Decimal("0.00")
        overall = Sale.objects.aggregate(total=Sum("total"), count=Count("id"))
        today = Sale.objects.filter(
            created_at__date=timezone.localdate()
        ).aggregate(total=Sum("total"))

        context["member_count"] = CustomUser.objects.count()
        context["total_sales"] = overall["total"] or zero
        context["transaction_count"] = overall["count"] or 0
        context["today_sales"] = today["total"] or zero
        context["product_count"] = Product.objects.count()
        context["low_stock"] = (
            Product.objects.filter(quantity__lte=5)
            .select_related("category").order_by("quantity", "name")[:5])
        context["recent_sales"] = (
            Sale.objects.select_related("cashier")[:5])
        return context


class CashierDashboardView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = "dashboard/cashier.html"

    def test_func(self):
        return self.request.user.role == CustomUser.Role.CASHIER

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        zero = Decimal("0.00")
        mine = Sale.objects.filter(cashier=self.request.user)
        today = mine.filter(
            created_at__date=timezone.localdate()
        ).aggregate(total=Sum("total"), count=Count("id"))

        context["today_sales"] = today["total"] or zero
        context["today_count"] = today["count"] or 0
        context["available_count"] = Product.objects.filter(quantity__gt=0).count()
        context["recent_sales"] = mine[:5]
        return context