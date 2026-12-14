from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from django.contrib.auth.models import User
from inventory.models import Stock, StockMovement
from products.models import Category, Product
from .models import Customer, Order


class OrderAPITests(APITestCase):
    def setUp(self):
        user = User.objects.create_user(
            username="orders_tester",
            password="TestPassword@123",
        )
        token = Token.objects.create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")

        category = Category.objects.create(name="Order Tests")
        self.product = Product.objects.create(
            name="Order Rice",
            category=category,
            barcode="ORDER-RICE-001",
            price="100.00",
            unit="kg",
        )
        self.stock = Stock.objects.create(
            product=self.product,
            quantity=10,
            reorder_level=2,
        )
        self.customer = Customer.objects.create(
            name="Test Customer",
            phone="9000000001",
            email="customer@example.com",
        )

    def create_order(self, quantity=2):
        return self.client.post(
            "/api/orders/orders/",
            {
                "customer": self.customer.id,
                "items": [{"product": self.product.id, "quantity": quantity}],
            },
            format="json",
        )

    def test_create_order_does_not_deduct_stock(self):
        response = self.create_order(quantity=3)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.stock.refresh_from_db()
        self.assertEqual(self.stock.quantity, 10)
        self.assertEqual(response.data["status"], "pending")
        self.assertFalse(response.data["stock_deducted"])

    def test_completing_order_deducts_stock_and_records_movement(self):
        response = self.create_order(quantity=3)
        order_id = response.data["id"]

        complete_response = self.client.post(
            f"/api/orders/orders/{order_id}/complete/"
        )

        self.assertEqual(complete_response.status_code, status.HTTP_200_OK)
        self.stock.refresh_from_db()
        order = Order.objects.get(pk=order_id)
        self.assertEqual(self.stock.quantity, 7)
        self.assertEqual(order.status, "completed")
        self.assertTrue(order.stock_deducted)
        self.assertEqual(StockMovement.objects.count(), 1)

    def test_completing_order_twice_does_not_deduct_twice(self):
        response = self.create_order(quantity=3)
        order_id = response.data["id"]

        first = self.client.post(
            f"/api/orders/orders/{order_id}/complete/"
        )
        second = self.client.post(
            f"/api/orders/orders/{order_id}/complete/"
        )

        self.assertEqual(first.status_code, status.HTTP_200_OK)
        self.assertEqual(second.status_code, status.HTTP_200_OK)
        self.stock.refresh_from_db()
        self.assertEqual(self.stock.quantity, 7)
        self.assertEqual(StockMovement.objects.count(), 1)

    def test_insufficient_stock_leaves_order_and_inventory_unchanged(self):
        response = self.create_order(quantity=11)
        order_id = response.data["id"]

        complete_response = self.client.post(
            f"/api/orders/orders/{order_id}/complete/"
        )

        self.assertEqual(
            complete_response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.stock.refresh_from_db()
        order = Order.objects.get(pk=order_id)
        self.assertEqual(self.stock.quantity, 10)
        self.assertEqual(order.status, "pending")
        self.assertFalse(order.stock_deducted)
        self.assertEqual(StockMovement.objects.count(), 0)

    def test_order_requires_at_least_one_item(self):
        response = self.client.post(
            "/api/orders/orders/",
            {"customer": self.customer.id, "items": []},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Order.objects.count(), 0)
