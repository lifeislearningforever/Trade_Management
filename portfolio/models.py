from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from decimal import Decimal
from orders.models import Stock


class Portfolio(models.Model):
    """
    Portfolio - Collection of holdings for a user
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='portfolios'
    )
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    initial_capital = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0.00')
    )
    current_cash = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0.00')
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'portfolios'
        verbose_name = _('Portfolio')
        verbose_name_plural = _('Portfolios')
        ordering = ['-created_at']
        unique_together = ['user', 'name']

    def __str__(self):
        return f"{self.user.username} - {self.name}"

    @property
    def total_invested(self):
        """Calculate total amount invested in holdings"""
        return sum(
            holding.total_cost for holding in self.holdings.filter(quantity__gt=0)
        )

    @property
    def current_value(self):
        """Calculate current portfolio value (cash + holdings)"""
        holdings_value = sum(
            holding.current_value for holding in self.holdings.filter(quantity__gt=0)
        )
        return self.current_cash + holdings_value

    @property
    def total_pnl(self):
        """Calculate total profit/loss"""
        return self.current_value - self.initial_capital

    @property
    def total_pnl_percentage(self):
        """Calculate total P&L percentage"""
        if self.initial_capital > 0:
            return (self.total_pnl / self.initial_capital) * 100
        return Decimal('0.00')


class Holding(models.Model):
    """
    Current stock holdings in a portfolio
    """
    portfolio = models.ForeignKey(
        Portfolio,
        on_delete=models.CASCADE,
        related_name='holdings'
    )
    stock = models.ForeignKey(
        Stock,
        on_delete=models.PROTECT,
        related_name='holdings'
    )
    quantity = models.IntegerField(default=0)
    average_buy_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00')
    )
    last_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Last known market price')
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'holdings'
        verbose_name = _('Holding')
        verbose_name_plural = _('Holdings')
        ordering = ['stock__symbol']
        unique_together = ['portfolio', 'stock']
        indexes = [
            models.Index(fields=['portfolio', 'stock']),
        ]

    def __str__(self):
        return f"{self.portfolio.name} - {self.stock.symbol} ({self.quantity})"

    @property
    def total_cost(self):
        """Calculate total investment in this holding"""
        return self.quantity * self.average_buy_price

    @property
    def current_value(self):
        """Calculate current market value of holding"""
        price = self.last_price or self.average_buy_price
        return self.quantity * price

    @property
    def unrealized_pnl(self):
        """Calculate unrealized profit/loss"""
        return self.current_value - self.total_cost

    @property
    def unrealized_pnl_percentage(self):
        """Calculate unrealized P&L percentage"""
        if self.total_cost > 0:
            return (self.unrealized_pnl / self.total_cost) * 100
        return Decimal('0.00')


class Position(models.Model):
    """
    Historical position tracking
    Snapshots of holdings at specific points in time
    """
    portfolio = models.ForeignKey(
        Portfolio,
        on_delete=models.CASCADE,
        related_name='positions'
    )
    stock = models.ForeignKey(
        Stock,
        on_delete=models.PROTECT,
        related_name='positions'
    )
    quantity = models.IntegerField()
    average_price = models.DecimalField(max_digits=10, decimal_places=2)
    market_price = models.DecimalField(max_digits=10, decimal_places=2)
    realized_pnl = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0.00')
    )
    unrealized_pnl = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0.00')
    )
    snapshot_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'positions'
        verbose_name = _('Position')
        verbose_name_plural = _('Positions')
        ordering = ['-snapshot_date']
        indexes = [
            models.Index(fields=['portfolio', 'snapshot_date']),
            models.Index(fields=['stock', 'snapshot_date']),
        ]

    def __str__(self):
        return f"{self.portfolio.name} - {self.stock.symbol} @ {self.snapshot_date}"


class Transaction(models.Model):
    """
    Transaction history for portfolio
    Tracks all money movements (deposits, withdrawals, dividends, etc.)
    """

    class TransactionType(models.TextChoices):
        DEPOSIT = 'DEPOSIT', _('Deposit')
        WITHDRAWAL = 'WITHDRAWAL', _('Withdrawal')
        DIVIDEND = 'DIVIDEND', _('Dividend')
        INTEREST = 'INTEREST', _('Interest')
        FEE = 'FEE', _('Fee')
        BUY = 'BUY', _('Stock Purchase')
        SELL = 'SELL', _('Stock Sale')
        OTHER = 'OTHER', _('Other')

    portfolio = models.ForeignKey(
        Portfolio,
        on_delete=models.CASCADE,
        related_name='transactions'
    )
    transaction_type = models.CharField(
        max_length=20,
        choices=TransactionType.choices
    )
    amount = models.DecimalField(max_digits=15, decimal_places=2)
    stock = models.ForeignKey(
        Stock,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='transactions'
    )
    description = models.TextField(blank=True, null=True)
    reference_id = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text=_('Reference to order/trade ID')
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'transactions'
        verbose_name = _('Transaction')
        verbose_name_plural = _('Transactions')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['portfolio', 'created_at']),
            models.Index(fields=['transaction_type']),
        ]

    def __str__(self):
        return f"{self.portfolio.name} - {self.transaction_type} - {self.amount}"
