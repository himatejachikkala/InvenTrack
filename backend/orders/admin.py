
from django.contrib import admin, messages
from django.core.exceptions import ValidationError

from .models import Customer, Order, OrderItem
from .services import complete_order


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "customer",
        "created_at",
        "status",
        "stock_deducted",
    )

    list_filter = ("status", "created_at")

    readonly_fields = ("status", "stock_deducted")

    inlines = [OrderItemInline]

    actions = ["complete_selected_orders"]

    @admin.action(description="Complete selected orders and deduct stock")
    def complete_selected_orders(self, request, queryset):

        for order in queryset:
            try:
                complete_order(order.id)

                self.message_user(
                    request,
                    f"Order {order.id} completed successfully. Stock deducted.",
                    level=messages.SUCCESS,
                )

            except ValidationError as error:
                self.message_user(
                    request,
                    f"Order {order.id}: {error.messages[0]}",
                    level=messages.ERROR,
                )


admin.site.register(Customer)
