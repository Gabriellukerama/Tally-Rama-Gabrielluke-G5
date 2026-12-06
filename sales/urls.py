from django.urls import path

from . import views

urlpatterns = [
    path("new/", views.SaleCreateView.as_view(), name="sale_new"),
    path("<int:pk>/", views.SaleDetailView.as_view(), name="sale_detail"),
]