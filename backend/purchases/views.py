from django.db import transaction
from django.core.exceptions import ValidationError as DjangoValidationError

from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import Supplier, Purchase, PurchaseItem
from .serializers import (
    SupplierSerializer,
    PurchaseSerializer,
    PurchaseCreateSerializer,
)
from .services import receive_purchase


class SupplierListCreateAPIView(generics.ListCreateAPIView):

    queryset = Supplier.objects.all().order_by("name")

    serializer_class = SupplierSerializer


class SupplierDetailAPIView(generics.RetrieveUpdateAPIView):

    queryset = Supplier.objects.all()

    serializer_class = SupplierSerializer


class PurchaseListCreateAPIView(generics.ListCreateAPIView):

    queryset = Purchase.objects.select_related(
        "supplier"
    ).prefetch_related(
        "items__product"
    ).order_by("-created_at")

    def get_serializer_class(self):
        if self.request.method == "POST":
            return PurchaseCreateSerializer

        return PurchaseSerializer

    @transaction.atomic
    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(data=request.data)

        serializer.is_valid(raise_exception=True)

        supplier = serializer.validated_data["supplier"]

        items = serializer.validated_data["items"]

        purchase = Purchase.objects.create(
            supplier=supplier
        )

        for item in items:
            PurchaseItem.objects.create(
                purchase=purchase,
                product=item["product"],
                quantity=item["quantity"],
                unit_cost=item["unit_cost"],
            )

        purchase = self.get_queryset().get(pk=purchase.pk)

        return Response(
            PurchaseSerializer(purchase).data,
            status=status.HTTP_201_CREATED
        )


class PurchaseDetailAPIView(generics.RetrieveAPIView):

    queryset = Purchase.objects.select_related(
        "supplier"
    ).prefetch_related(
        "items__product"
    )

    serializer_class = PurchaseSerializer


class ReceivePurchaseAPIView(APIView):

    def post(self, request, pk):

        try:
            receive_purchase(pk)

        except Purchase.DoesNotExist:
            return Response(
                {"error": "Purchase not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        except DjangoValidationError as error:
            return Response(
                {"error": error.messages[0]},
                status=status.HTTP_400_BAD_REQUEST
            )

        purchase = Purchase.objects.select_related(
            "supplier"
        ).prefetch_related(
            "items__product"
        ).get(pk=pk)

        return Response(
            {
                "message": (
                    "Purchase received successfully. "
                    "Inventory stock increased."
                ),
                "purchase": PurchaseSerializer(purchase).data,
            },
            status=status.HTTP_200_OK
        )