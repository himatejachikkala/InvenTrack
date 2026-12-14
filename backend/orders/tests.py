from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from django.contrib.auth.models import User
from inventory.models import Stock, StockMovement
from products.models import Category, Product
from .models import Customer, Order


class OrderAPITests(APITestCase):
    def setUp(self):
        user = User.objects.create_user(username="order_tester", password="TestPassword@123")
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {Token.objects.create(user=user).key}")
        category = Category.objects.create(name="Order Tests")
        self.product = Product.objects.create(
            name="Order Rice", category=category, barcode="ORD-001",
            price="100.00", unit="kg"
        )
        self.stock = Stock.objects.create(product=self.product, quantity=10)
        self.customer = Customer.objects.create(name="Test Customer", phone="9000000001")

    def create_order(self, items=None):
        return self.client.post("/api/orders/orders/", {
            "customer": self.customer.id,
            "items": items if items is not None else [
                {"product": self.product.id, "quantity": 2}
            ],
        }, format="json")

    def test_create_order_does_not_deduct_stock_until_completion(self):
        response = self.create_order()
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["status"], "pending")
        self.stock.refresh_from_db()
        self.assertEqual(self.stock.quantity, 10)
        self.assertEqual(response.data["total_amount"], "200.00")

    def test_complete_order_deducts_stock_and_records_movement(self):
        order_response = self.create_order()
        order_id = order_response.data["id"]
        response = self.client.post(f"/api/orders/orders/{order_id}/complete/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.stock.refresh_from_db()
        self.assertEqual(self.stock.quantity, 8)
        self.assertEqual(StockMovement.objects.count(), 1)
        order = Order.objects.get(pk=order_id)
        self.assertEqual(order.status, "completed")
        self.assertTrue(order.stock_deducted)

    def test_completing_order_twice_does_not_deduct_twice(self):
        order_id = self.create_order().data["id"]
        first = self.client.post(f"/api/orders/orders/{order_id}/complete/")
        second = self.client.post(f"/api/orders/orders/{order_id}/complete/")
        self.assertEqual(first.status_code, status.HTTP_200_OK)
        self.assertEqual(second.status_code, status.HTTP_200_OK)
        self.stock.refresh_from_db()
        self.assertEqual(self.stock.quantity, 8)
        self.assertEqual(StockMovement.objects.count(), 1)

    def test_insufficient_stock_leaves_order_and_stock_unchanged(self):
        order_id = self.create_order([
            {"product": self.product.id, "quantity": 11}
        ]).data["id"]
        response = self.client.post(f"/api/orders/orders/{order_id}/complete/")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.stock.refresh_from_db()
        self.assertEqual(self.stock.quantity, 10)
        self.assertEqual(StockMovement.objects.count(), 0)
        self.assertEqual(Order.objects.get(pk=order_id).status, "pending")

    def test_empty_order_items_are_rejected(self):
        response = self.create_order([])
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Order.objects.count(), 0)

    def test_repeated_product_lines_are_combined_for_stock_check(self):
        order_id = self.create_order([
            {"product": self.product.id, "quantity": 4},
            {"product": self.product.id, "quantity": 3},
        ]).data["id"]
        response = self.client.post(f"/api/orders/orders/{order_id}/complete/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.stock.refresh_from_db()
        self.assertEqual(self.stock.quantity, 3)
        self.assertEqual(StockMovement.objects.get().quantity, 7)

    def test_cancelled_order_cannot_be_completed(self):
        order_id = self.create_order().data["id"]
        order = Order.objects.get(pk=order_id)
        order.status = "cancelled"
        order.save(update_fields=["status"])
        response = self.client.post(f"/api/orders/orders/{order_id}/complete/")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.stock.refresh_from_db()
        self.assertEqual(self.stock.quantity, 10)
