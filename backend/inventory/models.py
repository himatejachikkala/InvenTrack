
from django.db import models
from products.models import Product


class Stock(models.Model):
    product = models.OneToOneField(
        Product,
        on_delete=models.PROTECT,
        related_name="stock"
    )
    quantity = models.PositiveIntegerField(default=0)
    reorder_level = models.PositiveIntegerField(default=5)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.product.name} - {self.quantity}"


class StockMovement(models.Model):

    MOVEMENT_TYPES = [
        ("IN", "Stock Added"),
        ("OUT", "Stock Reduced"),
    ]

    stock = models.ForeignKey(
        Stock,
        on_delete=models.PROTECT,
        related_name="movements"
    )

    movement_type = models.CharField(
        max_length=3,
        choices=MOVEMENT_TYPES
    )

    quantity = models.PositiveIntegerField()

    reason = models.CharField(max_length=255)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return (
            f"{self.stock.product.name} - "
            f"{self.movement_type} - {self.quantity}"
        )
