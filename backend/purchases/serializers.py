from rest_framework import serializers

from products.models import Product
from .models import Supplier, Purchase, PurchaseItem


class SupplierSerializer(serializers.ModelSerializer):

    class Meta:
        model = Supplier
        fields = [
            "id",
            "name",
            "phone",
            "email",
            "address",
        ]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get("request")
        if request and request.user.username == "inventrack_demo":
            data["phone"] = "Hidden in demo"
            data["email"] = "Hidden in demo"
            data["address"] = "Hidden in demo"
        return data


class PurchaseItemSerializer(serializers.ModelSerializer):

    product_name = serializers.CharField(
        source="product.name",
        read_only=True
    )

    product_unit = serializers.CharField(
        source="product.unit",
        read_only=True
    )

    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = PurchaseItem
        fields = [
            "id",
            "product",
            "product_name",
            "product_unit",
            "quantity",
            "unit_cost",
            "subtotal",
        ]

    def get_subtotal(self, obj):
        return obj.quantity * obj.unit_cost


class PurchaseCreateItemSerializer(serializers.Serializer):

    product = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all()
    )

    quantity = serializers.IntegerField(min_value=1)

    unit_cost = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=0
    )


class PurchaseSerializer(serializers.ModelSerializer):

    supplier_name = serializers.CharField(
        source="supplier.name",
        read_only=True
    )

    items = PurchaseItemSerializer(
        many=True,
        read_only=True
    )

    total_amount = serializers.SerializerMethodField()

    class Meta:
        model = Purchase
        fields = [
            "id",
            "supplier",
            "supplier_name",
            "created_at",
            "stock_added",
            "items",
            "total_amount",
        ]

    def get_total_amount(self, obj):
        return sum(
            item.quantity * item.unit_cost
            for item in obj.items.all()
        )


class PurchaseCreateSerializer(serializers.Serializer):

    supplier = serializers.PrimaryKeyRelatedField(
        queryset=Supplier.objects.all()
    )

    items = PurchaseCreateItemSerializer(many=True)

    def validate_items(self, value):
        if not value:
            raise serializers.ValidationError(
                "A purchase must contain at least one product."
            )

        return value