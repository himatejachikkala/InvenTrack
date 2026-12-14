
from django.db import migrations


def create_missing_stock(apps, schema_editor):
    Product = apps.get_model("products", "Product")
    Stock = apps.get_model("inventory", "Stock")

    existing_product_ids = Stock.objects.values_list(
        "product_id", flat=True
    )

    missing_stocks = [
        Stock(product_id=product_id, quantity=0, reorder_level=5)
        for product_id in Product.objects.exclude(
            id__in=existing_product_ids
        ).values_list("id", flat=True)
    ]

    Stock.objects.bulk_create(missing_stocks)


class Migration(migrations.Migration):

    dependencies = [
        ("inventory", "0002_stockmovement"),
        ("products", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(
            create_missing_stock,
            migrations.RunPython.noop,
        ),
    ]
