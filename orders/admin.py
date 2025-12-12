from django.contrib import admin
from .models import Stock, Order, Trade


@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    list_display = ('symbol', 'name', 'exchange', 'sector', 'is_active', 'created_at')
    list_filter = ('exchange', 'sector', 'is_active', 'created_at')
    search_fields = ('symbol', 'name', 'exchange')
    ordering = ('symbol',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'order_id', 'stock', 'order_type', 'order_side', 'quantity',
        'price', 'status', 'created_by', 'created_at'
    )
    list_filter = ('status', 'order_type', 'order_side', 'created_at')
    search_fields = ('order_id', 'stock__symbol', 'created_by__username')
    ordering = ('-created_at',)
    readonly_fields = ('order_id', 'created_at', 'updated_at', 'submitted_at', 'completed_at')

    fieldsets = (
        ('Order Information', {
            'fields': ('order_id', 'stock', 'order_type', 'order_side')
        }),
        ('Order Details', {
            'fields': ('quantity', 'price', 'stop_price', 'notes')
        }),
        ('Status', {
            'fields': ('status',)
        }),
        ('Maker-Checker', {
            'fields': ('created_by', 'approved_by', 'approved_at', 'rejection_reason')
        }),
        ('Execution', {
            'fields': ('filled_quantity', 'average_price', 'commission', 'external_order_id')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'submitted_at', 'completed_at')
        }),
    )


@admin.register(Trade)
class TradeAdmin(admin.ModelAdmin):
    list_display = ('trade_id', 'order', 'stock', 'quantity', 'price', 'executed_at')
    list_filter = ('executed_at',)
    search_fields = ('trade_id', 'order__order_id', 'stock__symbol')
    ordering = ('-executed_at',)
    readonly_fields = ('trade_id', 'executed_at')

    fieldsets = (
        ('Trade Information', {
            'fields': ('trade_id', 'order', 'stock')
        }),
        ('Trade Details', {
            'fields': ('quantity', 'price', 'commission', 'tax')
        }),
        ('Additional', {
            'fields': ('external_trade_id', 'notes', 'executed_at')
        }),
    )
