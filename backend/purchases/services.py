from collections import defaultdict

from django.core.exceptions import ValidationError
from django.db import transaction

from inventory.models import Stock, StockMovement
from .models import Purchase


@transaction.atomic
def receive_purchase(purchase_id):
    purchase = Purchase.objects.select_for_update().get(
        pk=purchase_id
    )

    if purchase.stock_added:
        raise ValidationError(
            "This purchase has already been received."
        )

    items = list(
        purchase.items.select_related("product").all()
    )

    if not items:
        raise ValidationError(
            "This purchase has no products."
        )

    received_quantities = defaultdict(int)

    for item in items:
        if item.quantity <= 0:
            raise ValidationError(
                "Purchase quantity must be greater than zero."
            )

        received_quantities[item.product_id] += item.quantity

    for product_id in received_quantities:
        Stock.objects.get_or_create(
            product_id=product_id,
            defaults={"quantity": 0}
        )

    stocks = {
        stock.product_id: stock
        for stock in Stock.objects.select_for_update()
        .filter(product_id__in=received_quantities)
        .order_by("product_id")
    }

    for product_id, quantity in received_quantities.items():
        stock = stocks[product_id]

        stock.quantity += quantity

        stock.save(
            update_fields=["quantity", "updated_at"]
        )

        StockMovement.objects.create(
            stock=stock,
            movement_type="IN",
            quantity=quantity,
            reason=f"Purchase #{purchase.id} received"
        )

    purchase.stock_added = True

    purchase.save(update_fields=["stock_added"])

    return purchase