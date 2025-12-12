from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.core.exceptions import PermissionDenied
from .models import Order, Stock, Trade
from .forms import OrderCreateForm, OrderApprovalForm


@login_required
def order_list(request):
    """List all orders created by the user"""
    if not request.user.can_create_order():
        raise PermissionDenied("You don't have permission to view orders")

    orders = Order.objects.filter(created_by=request.user).select_related('stock').order_by('-created_at')
    return render(request, 'orders/order_list.html', {'orders': orders})


@login_required
def order_create(request):
    """Create a new order (Maker role)"""
    if not request.user.can_create_order():
        raise PermissionDenied("You don't have permission to create orders")

    if request.method == 'POST':
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.created_by = request.user
            order.status = Order.OrderStatus.PENDING_APPROVAL
            order.save()
            messages.success(request, f'Order {order.order_id} created successfully and sent for approval!')
            return redirect('order_detail', pk=order.pk)
    else:
        form = OrderCreateForm()

    return render(request, 'orders/order_create.html', {'form': form})


@login_required
def order_detail(request, pk):
    """View order details"""
    order = get_object_or_404(Order, pk=pk)

    # Check permissions
    if not (order.created_by == request.user or request.user.can_approve_order() or request.user.is_admin_user()):
        raise PermissionDenied("You don't have permission to view this order")

    trades = Trade.objects.filter(order=order).order_by('-executed_at')

    return render(request, 'orders/order_detail.html', {
        'order': order,
        'trades': trades
    })


@login_required
def order_pending_approval(request):
    """List orders pending approval (Checker role)"""
    if not request.user.can_approve_order():
        raise PermissionDenied("You don't have permission to approve orders")

    orders = Order.objects.filter(
        status=Order.OrderStatus.PENDING_APPROVAL
    ).select_related('stock', 'created_by').order_by('-created_at')

    return render(request, 'orders/order_pending_approval.html', {'orders': orders})


@login_required
def order_approve(request, pk):
    """Approve or reject an order (Checker role)"""
    if not request.user.can_approve_order():
        raise PermissionDenied("You don't have permission to approve orders")

    order = get_object_or_404(Order, pk=pk)

    # Prevent approving own orders
    if order.created_by == request.user:
        messages.error(request, "You cannot approve your own order!")
        return redirect('order_pending_approval')

    if not order.can_be_approved:
        messages.error(request, "This order cannot be approved in its current status")
        return redirect('order_pending_approval')

    if request.method == 'POST':
        form = OrderApprovalForm(request.POST)
        if form.is_valid():
            action = form.cleaned_data['action']

            if action == 'approve':
                order.status = Order.OrderStatus.APPROVED
                order.approved_by = request.user
                order.approved_at = timezone.now()
                order.save()
                messages.success(request, f'Order {order.order_id} approved successfully!')
            else:
                order.status = Order.OrderStatus.REJECTED
                order.approved_by = request.user
                order.approved_at = timezone.now()
                order.rejection_reason = form.cleaned_data['rejection_reason']
                order.save()
                messages.warning(request, f'Order {order.order_id} rejected.')

            return redirect('order_pending_approval')
    else:
        form = OrderApprovalForm()

    return render(request, 'orders/order_approve.html', {
        'order': order,
        'form': form
    })


@login_required
def order_cancel(request, pk):
    """Cancel an order"""
    order = get_object_or_404(Order, pk=pk)

    # Check permissions
    if order.created_by != request.user and not request.user.is_admin_user():
        raise PermissionDenied("You don't have permission to cancel this order")

    if not order.can_be_cancelled:
        messages.error(request, "This order cannot be cancelled in its current status")
        return redirect('order_detail', pk=pk)

    if request.method == 'POST':
        order.status = Order.OrderStatus.CANCELLED
        order.save()
        messages.success(request, f'Order {order.order_id} cancelled successfully!')
        return redirect('order_list')

    return render(request, 'orders/order_cancel.html', {'order': order})
