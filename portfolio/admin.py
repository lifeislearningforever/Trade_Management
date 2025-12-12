from django.contrib import admin
from .models import Portfolio, Holding, Position, Transaction


@admin.register(Portfolio)
class PortfolioAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'initial_capital', 'current_cash', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'user__username')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Holding)
class HoldingAdmin(admin.ModelAdmin):
    list_display = ('portfolio', 'stock', 'quantity', 'average_buy_price', 'last_price', 'updated_at')
    list_filter = ('portfolio', 'created_at')
    search_fields = ('portfolio__name', 'stock__symbol')
    ordering = ('stock__symbol',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Position)
class PositionAdmin(admin.ModelAdmin):
    list_display = ('portfolio', 'stock', 'quantity', 'average_price', 'market_price', 'snapshot_date')
    list_filter = ('portfolio', 'snapshot_date')
    search_fields = ('portfolio__name', 'stock__symbol')
    ordering = ('-snapshot_date',)
    readonly_fields = ('snapshot_date',)


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('portfolio', 'transaction_type', 'amount', 'stock', 'created_at')
    list_filter = ('transaction_type', 'created_at')
    search_fields = ('portfolio__name', 'stock__symbol', 'reference_id')
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)
