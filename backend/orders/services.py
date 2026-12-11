
from collections import defaultdict

from django.core.exceptions import ValidationError
from django.db import transaction

from inventory.models import Stock, StockMovement
from .models import Order


@transaction.atomic
def complete_order(order_id):
    order = Order.objects.select_for_update().get(pk=order_id)

    # Prevent duplicate stock deduction.
    if order.stock_deducted:
        return

    if order.status == "cancelled":
        raise ValidationError(
            "Cancelled orders cannot be completed."
        )

    items = list(order.items.order_by("product_id"))

    if not items:
        raise ValidationError(
            "This order has no products."
        )

    # Calculate total quantity required for each product.
    required_quantities = defaultdict(int)

    for item in items:
        if item.quantity <= 0:
            raise ValidationError(
                "Order quantity must be greater than zero."
            )

        required_quantities[item.product_id] += item.quantity

    # Lock stock records.
    stocks = {
        stock.product_id: stock
        for stock in Stock.objects.select_for_update()
        .filter(product_id__in=required_quantities)
        .select_related("product")
        .order_by("product_id")
    }

    # Check stock availability before changing anything.
    for product_id, quantity in required_quantities.items():

        if product_id not in stocks:
            raise ValidationError(
                f"Stock record missing for product ID {product_id}."
            )

        stock = stocks[product_id]

        if stock.quantity < quantity:
            raise ValidationError(
                f"Insufficient stock for {stock.product.name}. "
                f"Available: {stock.quantity}, Required: {quantity}."
            )

    # Deduct stock and record each movement.
    for product_id, quantity in required_quantities.items():

        stock = stocks[product_id]

        stock.quantity -= quantity
        stock.save(update_fields=["quantity", "updated_at"])

        StockMovement.objects.create(
            stock=stock,
            movement_type="OUT",
            quantity=quantity,
            reason=f"Order #{order.id}"
        )

    # Mark order as completed.
    order.status = "completed"
    order.stock_deducted = True

    order.save(
        update_fields=["status", "stock_deducted"]
    )
