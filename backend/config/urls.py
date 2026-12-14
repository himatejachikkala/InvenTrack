
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),

    path(
        "api/auth/",
        include("accounts.urls")
    ),

    path(
        "api/inventory/",
        include("inventory.urls")
    ),

    path(
        "api/orders/",
        include("orders.urls")
    ),

    path(
        "api/",
        include("products.urls")
    ),

    path(
        "api/",
        include("purchases.urls")
    ),
]
