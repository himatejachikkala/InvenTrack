from django.urls import path

from .views import (
    LowStockListAPIView,
    StockAdjustmentAPIView,
    StockMovementListAPIView,
    dashboard_summary,
)

urlpatterns = [
    path("low-stock/", LowStockListAPIView.as_view(), name="low-stock"),
    path("dashboard/", dashboard_summary, name="dashboard"),
    path("adjustments/", StockAdjustmentAPIView.as_view(), name="adjustments"),
    path("movements/", StockMovementListAPIView.as_view(), name="movements"),
]