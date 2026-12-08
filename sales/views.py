from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Sum
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views import View
from django.views.generic import DetailView, ListView

from accounts.models import CustomUser
from products.models import Product
from .forms import SaleForm
from .models import Sale, SaleItem
from .services import SaleError, create_sale


def sales_scope(user):
    """Owners see every sale. Everyone else sees only their own."""
    if user.role == CustomUser.Role.OWNER:
        return Sale.objects.all()
    return Sale.objects.filter(cashier=user)


def sales_for(user):
    return sales_scope(user).select_related("cashier").prefetch_related("items")


def available_products():
    return list(
        Product.objects.filter(quantity__gt=0)
        .select_related("category").order_by("category__name", "name"))


class SaleCreateView(LoginRequiredMixin, View):
    template_name = "sales/register.html"

    def get(self, request):
        form = SaleForm(products=available_products())
        return render(request, self.template_name, {"form": form})

    def post(self, request):
        form = SaleForm(request.POST, products=available_products())
        if not form.is_valid():
            messages.error(request, "Please correct the errors below.")
            return render(request, self.template_name, {"form": form})
        try:
            sale = create_sale(
                request.user, form.items, form.cleaned_data["cash_received"])
        except SaleError as error:
            messages.error(request, str(error))
            form = SaleForm(request.POST, products=available_products())
            return render(request, self.template_name, {"form": form})
        messages.success(
            request, f"Sale #{sale.pk} recorded. Change: ₱{sale.change:.2f}")
        return redirect("sale_detail", pk=sale.pk)


class SaleDetailView(LoginRequiredMixin, DetailView):
    template_name = "sales/sale_detail.html"
    context_object_name = "sale"

    def get_queryset(self):
        # A cashier opening another cashier's sale gets a 404.
        return sales_for(self.request.user)


class SaleListView(LoginRequiredMixin, ListView):
    """History with totals on top. Cashiers see their own, the Owner sees all."""
    template_name = "sales/history.html"
    context_object_name = "sales"
    paginate_by = 20

    def get_queryset(self):
        return sales_for(self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        scope = sales_scope(user)
        zero = Decimal("0.00")

        overall = scope.aggregate(total=Sum("total"), count=Count("id"))
        today = scope.filter(
            created_at__date=timezone.localdate()
        ).aggregate(total=Sum("total"), count=Count("id"))
        items = SaleItem.objects.filter(sale__in=scope)

        context["overall_total"] = overall["total"] or zero
        context["overall_count"] = overall["count"] or 0
        context["today_total"] = today["total"] or zero
        context["today_count"] = today["count"] or 0
        context["items_sold"] = items.aggregate(n=Sum("quantity"))["n"] or 0
        context["top_products"] = (
            items.values("product_name")
            .annotate(qty=Sum("quantity"), revenue=Sum("subtotal"))
            .order_by("-qty", "product_name")[:5])
        if user.role == CustomUser.Role.OWNER:
            context["by_cashier"] = (
                scope.values("cashier__username")
                .annotate(count=Count("id"), total=Sum("total"))
                .order_by("-total"))
        return context