from django.urls import path

from . import views

urlpatterns = [
    path("new/", views.SaleCreateView.as_view(), name="sale_new"),
    path("history/", views.SaleListView.as_view(), name="sale_history"),
    path("summary/", views.SalesSummaryView.as_view(), name="sales_summary"),
    path("<int:pk>/", views.SaleDetailView.as_view(), name="sale_detail"),
]