
from django.db import models, transaction
from django.db.models import Sum

from rest_framework import serializers, status
from rest_framework.decorators import api_view
from rest_framework.generics import ListAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Stock, StockMovement
from .serializers import (
    LowStockSerializer,
    StockAdjustmentSerializer,
    StockMovementSerializer,
)

from products.models import Product
from orders.models import Order
from purchases.models import Purchase


class LowStockListAPIView(ListAPIView):
    serializer_class = LowStockSerializer

    def get_queryset(self):
        return Stock.objects.filter(
            quantity__lte=models.F("reorder_level")
        ).select_related(
            "product",
            "product__category"
        ).order_by("quantity")


class StockAdjustmentAPIView(APIView):

    def post(self, request):
        serializer = StockAdjustmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        stock_id = serializer.validated_data["stock"].id
        movement_type = serializer.validated_data["movement_type"]
        quantity = serializer.validated_data["quantity"]
        reason = serializer.validated_data["reason"]

        with transaction.atomic():
            stock = Stock.objects.select_for_update().get(
                id=stock_id
            )

            if movement_type == "OUT" and quantity > stock.quantity:
                raise serializers.ValidationError({
                    "quantity": "Not enough stock available."
                })

            if movement_type == "IN":
                stock.quantity += quantity
            else:
                stock.quantity -= quantity

            stock.save(update_fields=["quantity", "updated_at"])

            movement = StockMovement.objects.create(
                stock=stock,
                movement_type=movement_type,
                quantity=quantity,
                reason=reason
            )

        return Response(
            StockMovementSerializer(movement).data,
            status=status.HTTP_201_CREATED
        )


class StockMovementListAPIView(ListAPIView):
    serializer_class = StockMovementSerializer

    queryset = StockMovement.objects.select_related(
        "stock",
        "stock__product"
    ).order_by("-created_at")


@api_view(["GET"])
def dashboard_summary(request):

    stocks = Stock.objects.select_related(
        "product",
        "product__category"
    ).order_by("product__name")

    low_stock_items = list(
        stocks.filter(
            quantity__lte=models.F("reorder_level")
        ).values(
            "id",
            "product__name",
            "product__category__name",
            "quantity",
            "reorder_level",
        )
    )

    inventory = list(
        stocks.values(
            "id",
            "product__name",
            "product__category__name",
            "quantity",
            "reorder_level",
            "product__unit",
        )
    )

    total_stock = stocks.aggregate(
        total=Sum("quantity")
    )["total"] or 0

    recent_activity = []

    for order in Order.objects.select_related(
        "customer"
    ).order_by("-created_at")[:5]:

        recent_activity.append({
            "type": "order",
            "id": order.id,
            "title": f"Order {order.status}",
            "description": f"Order #{order.id} · {order.customer.name}",
            "status": order.status,
            "created_at": order.created_at.isoformat(),
        })

    for purchase in Purchase.objects.select_related(
        "supplier"
    ).order_by("-created_at")[:5]:

        recent_activity.append({
            "type": "purchase",
            "id": purchase.id,
            "title": (
                "Purchase received"
                if purchase.stock_added
                else "Purchase created"
            ),
            "description": (
                f"Purchase #{purchase.id} · {purchase.supplier.name}"
            ),
            "status": "received" if purchase.stock_added else "pending",
            "created_at": purchase.created_at.isoformat(),
        })

    for movement in StockMovement.objects.select_related(
        "stock",
        "stock__product"
    ).order_by("-created_at")[:5]:
        movement_label = (
            "Stock added"
            if movement.movement_type == "IN"
            else "Stock reduced"
        )
        recent_activity.append({
            "type": "adjustment",
            "id": movement.id,
            "title": movement_label,
            "description": (
                f"{movement.stock.product.name} · "
                f"{movement.quantity} units · {movement.reason}"
            ),
            "status": movement.movement_type,
            "created_at": movement.created_at.isoformat(),
        })

    recent_activity.sort(
        key=lambda item: item["created_at"],
        reverse=True
    )

    data = {
        "total_products": Product.objects.count(),
        "total_stock": total_stock,
        "total_orders": Order.objects.count(),
        "total_purchases": Purchase.objects.count(),
        "low_stock_count": len(low_stock_items),
        "inventory": inventory,
        "low_stock_items": low_stock_items,
        "recent_activity": recent_activity[:5],
    }

    return Response(data)
