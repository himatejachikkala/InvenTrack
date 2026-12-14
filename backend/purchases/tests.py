from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from django.contrib.auth.models import User
from inventory.models import Stock, StockMovement
from products.models import Category, Product
from .models import Purchase, Supplier


class PurchaseAPITests(APITestCase):
    def setUp(self):
        user = User.objects.create_user(
            username="purchases_tester",
            password="TestPassword@123",
        )
        token = Token.objects.create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")

        category = Category.objects.create(name="Purchase Tests")
        self.product = Product.objects.create(
            name="Purchase Rice",
            category=category,
            barcode="PURCHASE-RICE-001",
            price="100.00",
            unit="kg",
        )
        self.stock = Stock.objects.create(
            product=self.product,
            quantity=4,
            reorder_level=2,
        )
        self.supplier = Supplier.objects.create(
            name="Test Supplier",
            phone="9000000002",
            email="supplier@example.com",
            address="Test Address",
        )

    def create_purchase(self, quantity=6):
        return self.client.post(
            "/api/purchases/",
            {
                "supplier": self.supplier.id,
                "items": [{
                    "product": self.product.id,
                    "quantity": quantity,
                    "unit_cost": "75.00",
                }],
            },
            format="json",
        )

    def test_creating_purchase_does_not_change_stock(self):
        response = self.create_purchase()

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.stock.refresh_from_db()
        self.assertEqual(self.stock.quantity, 4)
        self.assertFalse(response.data["stock_added"])

    def test_receiving_purchase_increases_stock_and_records_movement(self):
        response = self.create_purchase(quantity=6)
        purchase_id = response.data["id"]

        receive_response = self.client.post(
            f"/api/purchases/{purchase_id}/receive/"
        )

        self.assertEqual(receive_response.status_code, status.HTTP_200_OK)
        self.stock.refresh_from_db()
        purchase = Purchase.objects.get(pk=purchase_id)
        self.assertEqual(self.stock.quantity, 10)
        self.assertTrue(purchase.stock_added)
        self.assertEqual(StockMovement.objects.count(), 1)

    def test_purchase_cannot_be_received_twice(self):
        response = self.create_purchase(quantity=6)
        purchase_id = response.data["id"]

        first = self.client.post(
            f"/api/purchases/{purchase_id}/receive/"
        )
        second = self.client.post(
            f"/api/purchases/{purchase_id}/receive/"
        )

        self.assertEqual(first.status_code, status.HTTP_200_OK)
        self.assertEqual(second.status_code, status.HTTP_400_BAD_REQUEST)
        self.stock.refresh_from_db()
        self.assertEqual(self.stock.quantity, 10)
        self.assertEqual(StockMovement.objects.count(), 1)

    def test_purchase_requires_at_least_one_item(self):
        response = self.client.post(
            "/api/purchases/",
            {"supplier": self.supplier.id, "items": []},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Purchase.objects.count(), 0)
