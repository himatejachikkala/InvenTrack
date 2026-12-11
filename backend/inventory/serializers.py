
from rest_framework import serializers
from .models import Stock, StockMovement


class LowStockSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(
        source="product.name",
        read_only=True
    )
    category = serializers.CharField(
        source="product.category.name",
        read_only=True
    )

    class Meta:
        model = Stock
        fields = [
            "id",
            "product",
            "product_name",
            "category",
            "quantity",
            "reorder_level",
            "updated_at",
        ]


class StockAdjustmentSerializer(serializers.Serializer):
    stock = serializers.PrimaryKeyRelatedField(
        queryset=Stock.objects.all()
    )
    movement_type = serializers.ChoiceField(
        choices=["IN", "OUT"]
    )
    quantity = serializers.IntegerField(min_value=1)
    reason = serializers.CharField(
        max_length=255,
        allow_blank=False
    )


class StockMovementSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(
        source="stock.product.name",
        read_only=True
    )

    class Meta:
        model = StockMovement
        fields = [
            "id",
            "stock",
            "product_name",
            "movement_type",
            "quantity",
            "reason",
            "created_at",
        ]
