from decimal import Decimal

from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from django.contrib.auth.models import User
from inventory.models import Stock, StockMovement
from .models import Category, Product


class ProductAPITests(APITestCase):
    def setUp(self):
        user = User.objects.create_user(username="product_tester", password="TestPassword@123")
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {Token.objects.create(user=user).key}")
        self.category = Category.objects.create(name="Groceries")
        self.payload = {
            "name": "Test Rice",
            "category": self.category.id,
            "barcode": "TEST-RICE-001",
            "price": "120.00",
            "unit": "kg",
        }

    def test_create_product_creates_zero_stock_record(self):
        response = self.client.post("/api/products/", self.payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        product = Product.objects.get(pk=response.data["id"])
        self.assertEqual(product.price, Decimal("120.00"))
        self.assertEqual(product.stock.quantity, 0)

    def test_negative_or_zero_price_is_rejected(self):
        for invalid_price in ("0.00", "-1.00"):
            payload = {**self.payload, "barcode": f"INVALID-{invalid_price}", "price": invalid_price}
            response = self.client.post("/api/products/", payload, format="json")
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_duplicate_barcode_is_rejected(self):
        self.client.post("/api/products/", self.payload, format="json")
        response = self.client.post("/api/products/", self.payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_product_can_be_updated(self):
        product = Product.objects.create(
            category=self.category, name="Old Name", barcode="OLD-001",
            price=Decimal("10.00"), unit="kg"
        )
        Stock.objects.create(product=product)
        response = self.client.patch(
            f"/api/products/{product.id}/",
            {"name": "New Name"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        product.refresh_from_db()
        self.assertEqual(product.name, "New Name")

    def test_product_with_stock_cannot_be_deleted(self):
        product = Product.objects.create(
            category=self.category, name="Stocked Rice", barcode="STOCK-001",
            price=Decimal("10.00"), unit="kg"
        )
        Stock.objects.create(product=product, quantity=5)
        response = self.client.delete(f"/api/products/{product.id}/")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertTrue(Product.objects.filter(pk=product.id).exists())

    def test_product_with_movement_history_cannot_be_deleted(self):
        product = Product.objects.create(
            category=self.category, name="Moved Rice", barcode="MOVED-001",
            price=Decimal("10.00"), unit="kg"
        )
        stock = Stock.objects.create(product=product)
        StockMovement.objects.create(
            stock=stock, movement_type="IN", quantity=2, reason="Test entry"
        )
        response = self.client.delete(f"/api/products/{product.id}/")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertTrue(Product.objects.filter(pk=product.id).exists())

    def test_empty_product_can_be_deleted(self):
        product = Product.objects.create(
            category=self.category, name="Empty Rice", barcode="EMPTY-001",
            price=Decimal("10.00"), unit="kg"
        )
        Stock.objects.create(product=product)
        response = self.client.delete(f"/api/products/{product.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Product.objects.filter(pk=product.id).exists())
