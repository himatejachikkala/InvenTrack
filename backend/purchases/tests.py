from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from django.contrib.auth.models import User
from inventory.models import Stock, StockMovement
from products.models import Category, Product
from .models import Purchase, Supplier


class PurchaseAPITests(APITestCase):
    def setUp(self):
        user = User.objects.create_user(username="purchase_tester", password="TestPassword@123")
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {Token.objects.create(user=user).key}")
        category = Category.objects.create(name="Purchase Tests")
        self.product = Product.objects.create(
            name="Purchase Rice", category=category, barcode="PUR-001",
            price="90.00", unit="kg"
        )
        self.stock = Stock.objects.create(product=self.product, quantity=3)
        self.supplier = Supplier.objects.create(name="Test Supplier", phone="9000000002")

    def create_purchase(self, items=None):
        return self.client.post("/api/purchases/", {
            "supplier": self.supplier.id,
            "items": items if items is not None else [{
                "product": self.product.id, "quantity": 5, "unit_cost": "70.00"
            }],
        }, format="json")

    def test_create_purchase_does_not_change_stock(self):
        response = self.create_purchase()
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertFalse(response.data["stock_added"])
        self.stock.refresh_from_db()
        self.assertEqual(self.stock.quantity, 3)
        self.assertEqual(response.data["total_amount"], "350.00")

    def test_receive_purchase_adds_stock_and_records_movement(self):
        purchase_id = self.create_purchase().data["id"]
        response = self.client.post(f"/api/purchases/{purchase_id}/receive/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.stock.refresh_from_db()
        self.assertEqual(self.stock.quantity, 8)
        self.assertTrue(Purchase.objects.get(pk=purchase_id).stock_added)
        self.assertEqual(StockMovement.objects.count(), 1)
        self.assertEqual(StockMovement.objects.get().movement_type, "IN")

    def test_receiving_purchase_twice_does_not_add_stock_twice(self):
        purchase_id = self.create_purchase().data["id"]
        first = self.client.post(f"/api/purchases/{purchase_id}/receive/")
        second = self.client.post(f"/api/purchases/{purchase_id}/receive/")
        self.assertEqual(first.status_code, status.HTTP_200_OK)
        self.assertEqual(second.status_code, status.HTTP_400_BAD_REQUEST)
        self.stock.refresh_from_db()
        self.assertEqual(self.stock.quantity, 8)
        self.assertEqual(StockMovement.objects.count(), 1)

    def test_empty_purchase_items_are_rejected(self):
        response = self.create_purchase([])
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Purchase.objects.count(), 0)

    def test_duplicate_product_lines_are_aggregated_when_received(self):
        purchase_id = self.create_purchase([
            {"product": self.product.id, "quantity": 2, "unit_cost": "70.00"},
            {"product": self.product.id, "quantity": 4, "unit_cost": "65.00"},
        ]).data["id"]
        response = self.client.post(f"/api/purchases/{purchase_id}/receive/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.stock.refresh_from_db()
        self.assertEqual(self.stock.quantity, 9)
        self.assertEqual(StockMovement.objects.get().quantity, 6)

    def test_supplier_duplicate_phone_is_rejected(self):
        response = self.client.post("/api/suppliers/", {
            "name": "Another Supplier", "phone": self.supplier.phone,
            "email": "", "address": "",
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
