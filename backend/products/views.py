
from django.db import transaction
from rest_framework.generics import ListCreateAPIView
from rest_framework.viewsets import ModelViewSet
from rest_framework.exceptions import ValidationError

from .models import Product, Category
from .serializers import ProductSerializer, CategorySerializer
from inventory.models import Stock


class ProductViewSet(ModelViewSet):
    queryset = Product.objects.select_related(
        "category"
    ).all().order_by("id")

    serializer_class = ProductSerializer

    def perform_create(self, serializer):
        with transaction.atomic():
            product = serializer.save()
            Stock.objects.create(product=product)

    def perform_destroy(self, instance):
        stock = Stock.objects.filter(product=instance).first()

        if stock:
            if stock.quantity > 0 or stock.movements.exists():
                raise ValidationError(
                    "Cannot delete this product because it has stock or stock movement history."
                )

            stock.delete()

        instance.delete()


class CategoryListAPIView(ListCreateAPIView):
    queryset = Category.objects.all().order_by("name")
    serializer_class = CategorySerializer
