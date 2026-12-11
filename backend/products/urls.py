
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import ProductViewSet, CategoryListAPIView

router = DefaultRouter()
router.register("products", ProductViewSet, basename="product")

urlpatterns = [
    path("categories/", CategoryListAPIView.as_view(), name="categories"),
    path("", include(router.urls)),
]
