
from django.contrib import admin, messages
from django.core.exceptions import ValidationError

from .models import Supplier, Purchase, PurchaseItem
from .services import receive_purchase


class PurchaseItemInline(admin.TabularInline):
    model = PurchaseItem
    extra = 1

    def has_add_permission(self, request, obj=None):
        if obj and obj.stock_added:
            return False
        return super().has_add_permission(request, obj)

    def has_change_permission(self, request, obj=None):
        if obj and obj.stock_added:
            return False
        return super().has_change_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        if obj and obj.stock_added:
            return False
        return super().has_delete_permission(request, obj)


@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = ("id", "supplier", "created_at", "stock_added")
    readonly_fields = ("stock_added",)
    inlines = [PurchaseItemInline]
    actions = ["receive_selected_purchases"]

    @admin.action(description="Receive purchases and increase stock")
    def receive_selected_purchases(self, request, queryset):

        for purchase in queryset:
            try:
                receive_purchase(purchase.id)

                self.message_user(
                    request,
                    f"Purchase {purchase.id} received. Stock increased.",
                    level=messages.SUCCESS,
                )

            except ValidationError as error:
                self.message_user(
                    request,
                    f"Purchase {purchase.id}: {error.messages[0]}",
                    level=messages.ERROR,
                )


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "email")
    search_fields = ("name", "phone")
