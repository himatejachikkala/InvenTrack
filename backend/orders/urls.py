
from django.urls import path

from .views import (
    CustomerListCreateAPIView,
    OrderListCreateAPIView,
    OrderDetailAPIView,
    CompleteOrderAPIView,
)

urlpatterns = [
    path("customers/", CustomerListCreateAPIView.as_view(), name="customers"),

    path("orders/", OrderListCreateAPIView.as_view(), name="orders"),

    path("orders/<int:pk>/", OrderDetailAPIView.as_view(), name="order-detail"),

    path(
        "orders/<int:pk>/complete/",
        CompleteOrderAPIView.as_view(),
        name="complete-order"
    ),
]
