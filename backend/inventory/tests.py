from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from django.contrib.auth.models import User
from products.models import Category, Product
from .models import Stock, StockMovement


class InventoryAPITests(APITestCase):
    def setUp(self):
        user = User.objects.create_user(username="inventory_tester", password="TestPassword@123")
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {Token.objects.create(user=user).key}")
        category = Category.objects.create(name="Inventory Tests")
        self.product = Product.objects.create(
            name="Inventory Rice", category=category, barcode="INV-001",
            price="50.00", unit="kg"
        )
        self.stock = Stock.objects.create(product=self.product, quantity=10, reorder_level=5)

    def test_stock_in_creates_movement_and_increases_quantity(self):
        response = self.client.post("/api/inventory/adjustments/", {
            "stock": self.stock.id, "movement_type": "IN",
            "quantity": 4, "reason": "Restock",
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.stock.refresh_from_db()
        self.assertEqual(self.stock.quantity, 14)
        self.assertEqual(StockMovement.objects.count(), 1)
        self.assertEqual(StockMovement.objects.get().movement_type, "IN")

    def test_stock_out_decreases_quantity(self):
        response = self.client.post("/api/inventory/adjustments/", {
            "stock": self.stock.id, "movement_type": "OUT",
            "quantity": 3, "reason": "Damaged goods",
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.stock.refresh_from_db()
        self.assertEqual(self.stock.quantity, 7)

    def test_stock_out_cannot_exceed_available_quantity(self):
        response = self.client.post("/api/inventory/adjustments/", {
            "stock": self.stock.id, "movement_type": "OUT",
            "quantity": 11, "reason": "Invalid reduction",
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.stock.refresh_from_db()
        self.assertEqual(self.stock.quantity, 10)
        self.assertEqual(StockMovement.objects.count(), 0)

    def test_invalid_zero_quantity_is_rejected(self):
        response = self.client.post("/api/inventory/adjustments/", {
            "stock": self.stock.id, "movement_type": "IN",
            "quantity": 0, "reason": "Zero",
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(StockMovement.objects.count(), 0)

    def test_low_stock_endpoint_uses_reorder_level(self):
        response = self.client.get("/api/inventory/low-stock/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)
        self.stock.quantity = 5
        self.stock.save()
        response = self.client.get("/api/inventory/low-stock/")
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["product_name"], "Inventory Rice")

    def test_dashboard_returns_inventory_totals(self):
        response = self.client.get("/api/inventory/dashboard/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["total_products"], 1)
        self.assertEqual(response.data["total_stock"], 10)
        self.assertEqual(response.data["low_stock_count"], 0)

    def test_dashboard_includes_recent_stock_adjustments(self):
        self.client.post("/api/inventory/adjustments/", {
            "stock": self.stock.id,
            "movement_type": "IN",
            "quantity": 2,
            "reason": "Dashboard activity test",
        }, format="json")

        response = self.client.get("/api/inventory/dashboard/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        activity = response.data["recent_activity"]
        self.assertTrue(any(
            item["type"] == "adjustment"
            and "Dashboard activity test" in item["description"]
            for item in activity
        ))
