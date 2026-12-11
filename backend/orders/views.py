
from django.db import transaction
from django.core.exceptions import ValidationError as DjangoValidationError

from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError

from .models import Customer, Order, OrderItem
from .serializers import (
    CustomerSerializer,
    OrderSerializer,
    OrderCreateSerializer,
)
from .services import complete_order


class CustomerListCreateAPIView(generics.ListCreateAPIView):
    queryset = Customer.objects.all().order_by("name")
    serializer_class = CustomerSerializer


class OrderListCreateAPIView(generics.ListCreateAPIView):
    queryset = Order.objects.select_related(
        "customer"
    ).prefetch_related(
        "items__product"
    ).order_by("-created_at")

    def get_serializer_class(self):
        if self.request.method == "POST":
            return OrderCreateSerializer

        return OrderSerializer

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        customer = serializer.validated_data["customer"]
        items = serializer.validated_data["items"]

        order = Order.objects.create(customer=customer)

        for item in items:
            product = item["product"]

            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=item["quantity"],
                unit_price=product.price,
            )

        return Response(
            OrderSerializer(order).data,
            status=status.HTTP_201_CREATED
        )


class OrderDetailAPIView(generics.RetrieveAPIView):
    queryset = Order.objects.select_related(
        "customer"
    ).prefetch_related(
        "items__product"
    )

    serializer_class = OrderSerializer


class CompleteOrderAPIView(APIView):

    def post(self, request, pk):
        try:
            complete_order(pk)

        except Order.DoesNotExist:
            return Response(
                {"error": "Order not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        except DjangoValidationError as error:
            return Response(
                {"error": error.messages[0]},
                status=status.HTTP_400_BAD_REQUEST
            )

        order = Order.objects.select_related(
            "customer"
        ).prefetch_related(
            "items__product"
        ).get(pk=pk)

        return Response(
            {
                "message": "Order completed successfully. Stock deducted.",
                "order": OrderSerializer(order).data,
            },
            status=status.HTTP_200_OK
        )
