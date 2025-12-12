from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator
from decimal import Decimal


class Stock(models.Model):
    """
    Stock/Asset master data
    """
    symbol = models.CharField(max_length=20, unique=True, help_text=_('Stock ticker symbol'))
    name = models.CharField(max_length=200)
    exchange = models.CharField(max_length=50, help_text=_('Stock exchange (NSE, BSE, NYSE, etc.)'))
    sector = models.CharField(max_length=100, blank=True, null=True)
    industry = models.CharField(max_length=100, blank=True, null=True)
    market_cap = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'stocks'
        verbose_name = _('Stock')
        verbose_name_plural = _('Stocks')
        ordering = ['symbol']
        indexes = [
            models.Index(fields=['symbol']),
            models.Index(fields=['exchange']),
        ]

    def __str__(self):
        return f"{self.symbol} - {self.name}"


class Order(models.Model):
    """
    Order model implementing State Pattern for order lifecycle
    Supports Maker-Checker workflow
    """

    class OrderType(models.TextChoices):
        MARKET = 'MARKET', _('Market Order')
        LIMIT = 'LIMIT', _('Limit Order')
        STOP_LOSS = 'STOP_LOSS', _('Stop Loss')
        STOP_LOSS_LIMIT = 'STOP_LOSS_LIMIT', _('Stop Loss Limit')

    class OrderSide(models.TextChoices):
        BUY = 'BUY', _('Buy')
        SELL = 'SELL', _('Sell')

    class OrderStatus(models.TextChoices):
        DRAFT = 'DRAFT', _('Draft')
        PENDING_APPROVAL = 'PENDING_APPROVAL', _('Pending Approval')
        APPROVED = 'APPROVED', _('Approved')
        REJECTED = 'REJECTED', _('Rejected')
        SUBMITTED = 'SUBMITTED', _('Submitted to Exchange')
        PARTIALLY_FILLED = 'PARTIALLY_FILLED', _('Partially Filled')
        FILLED = 'FILLED', _('Filled')
        CANCELLED = 'CANCELLED', _('Cancelled')
        FAILED = 'FAILED', _('Failed')

    # Order identification
    order_id = models.CharField(max_length=50, unique=True, editable=False)
    stock = models.ForeignKey(Stock, on_delete=models.PROTECT, related_name='orders')

    # Order details
    order_type = models.CharField(max_length=20, choices=OrderType.choices)
    order_side = models.CharField(max_length=10, choices=OrderSide.choices)
    quantity = models.IntegerField(validators=[MinValueValidator(1)])
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Price for limit orders')
    )
    stop_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Trigger price for stop orders')
    )

    # Status and workflow
    status = models.CharField(
        max_length=20,
        choices=OrderStatus.choices,
        default=OrderStatus.DRAFT
    )

    # Maker-Checker fields
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='created_orders'
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_orders'
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True, null=True)

    # Execution details
    filled_quantity = models.IntegerField(default=0)
    average_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    commission = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    # Additional fields
    notes = models.TextField(blank=True, null=True)
    external_order_id = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        db_table = 'orders'
        verbose_name = _('Order')
        verbose_name_plural = _('Orders')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['order_id']),
            models.Index(fields=['status', 'created_at']),
            models.Index(fields=['created_by', 'status']),
            models.Index(fields=['stock', 'status']),
        ]

    def __str__(self):
        return f"{self.order_id} - {self.stock.symbol} {self.order_side} {self.quantity}"

    def save(self, *args, **kwargs):
        if not self.order_id:
            # Generate order ID
            import uuid
            self.order_id = f"ORD-{uuid.uuid4().hex[:12].upper()}"
        super().save(*args, **kwargs)

    @property
    def is_pending_approval(self):
        """Check if order needs approval"""
        return self.status == self.OrderStatus.PENDING_APPROVAL

    @property
    def can_be_approved(self):
        """Check if order can be approved"""
        return self.status in [self.OrderStatus.PENDING_APPROVAL]

    @property
    def can_be_cancelled(self):
        """Check if order can be cancelled"""
        return self.status in [
            self.OrderStatus.DRAFT,
            self.OrderStatus.PENDING_APPROVAL,
            self.OrderStatus.APPROVED
        ]

    @property
    def total_value(self):
        """Calculate total order value"""
        if self.average_price:
            return self.filled_quantity * self.average_price
        elif self.price:
            return self.quantity * self.price
        return Decimal('0.00')


class Trade(models.Model):
    """
    Trade execution records
    Represents actual fills/executions of orders
    """
    trade_id = models.CharField(max_length=50, unique=True, editable=False)
    order = models.ForeignKey(Order, on_delete=models.PROTECT, related_name='trades')
    stock = models.ForeignKey(Stock, on_delete=models.PROTECT, related_name='trades')

    # Trade details
    quantity = models.IntegerField(validators=[MinValueValidator(1)])
    price = models.DecimalField(max_digits=10, decimal_places=2)
    commission = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    tax = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))

    # Trade metadata
    executed_at = models.DateTimeField(auto_now_add=True)
    external_trade_id = models.CharField(max_length=100, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)

    class Meta:
        db_table = 'trades'
        verbose_name = _('Trade')
        verbose_name_plural = _('Trades')
        ordering = ['-executed_at']
        indexes = [
            models.Index(fields=['trade_id']),
            models.Index(fields=['order']),
            models.Index(fields=['stock', 'executed_at']),
        ]

    def __str__(self):
        return f"{self.trade_id} - {self.stock.symbol} @ {self.price}"

    def save(self, *args, **kwargs):
        if not self.trade_id:
            import uuid
            self.trade_id = f"TRD-{uuid.uuid4().hex[:12].upper()}"
        super().save(*args, **kwargs)

    @property
    def total_value(self):
        """Calculate total trade value including costs"""
        return (self.quantity * self.price) + self.commission + self.tax

    @property
    def net_value(self):
        """Calculate net trade value"""
        return self.quantity * self.price
