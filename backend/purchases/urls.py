from django.urls import path

from .views import (
    SupplierListCreateAPIView,
    SupplierDetailAPIView,
    PurchaseListCreateAPIView,
    PurchaseDetailAPIView,
    ReceivePurchaseAPIView,
)

urlpatterns = [
    path(
        "suppliers/",
        SupplierListCreateAPIView.as_view(),
        name="suppliers"
    ),

    path(
        "suppliers/<int:pk>/",
        SupplierDetailAPIView.as_view(),
        name="supplier-detail"
    ),

    path(
        "purchases/",
        PurchaseListCreateAPIView.as_view(),
        name="purchases"
    ),

    path(
        "purchases/<int:pk>/",
        PurchaseDetailAPIView.as_view(),
        name="purchase-detail"
    ),

    path(
        "purchases/<int:pk>/receive/",
        ReceivePurchaseAPIView.as_view(),
        name="receive-purchase"
    ),
]