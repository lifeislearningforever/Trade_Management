from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import UserRegistrationForm
from orders.models import Order
from portfolio.models import Portfolio


def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'Account created successfully for {user.username}! Please login.')
            return redirect('login')
    else:
        form = UserRegistrationForm()

    return render(request, 'registration/register.html', {'form': form})


@login_required
def dashboard(request):
    """Main dashboard view with role-based statistics"""
    context = {}

    # Get user statistics
    if request.user.can_create_order():
        context['my_orders_count'] = Order.objects.filter(created_by=request.user).count()
        context['pending_orders'] = Order.objects.filter(
            created_by=request.user,
            status=Order.OrderStatus.PENDING_APPROVAL
        ).count()

    if request.user.can_approve_order():
        context['orders_pending_approval'] = Order.objects.filter(
            status=Order.OrderStatus.PENDING_APPROVAL
        ).count()

    # Get portfolio statistics
    portfolios = Portfolio.objects.filter(user=request.user, is_active=True)
    context['portfolios'] = portfolios
    context['total_portfolios'] = portfolios.count()

    if portfolios.exists():
        total_value = sum(p.current_value for p in portfolios)
        total_invested = sum(p.initial_capital for p in portfolios)
        context['total_portfolio_value'] = total_value
        context['total_invested'] = total_invested
        context['total_pnl'] = total_value - total_invested

    # Recent orders
    context['recent_orders'] = Order.objects.select_related('stock', 'created_by').order_by('-created_at')[:10]

    return render(request, 'dashboard.html', context)
