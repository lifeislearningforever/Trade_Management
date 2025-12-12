from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Portfolio, Holding, Transaction
from .forms import PortfolioCreateForm


@login_required
def portfolio_list(request):
    """List all portfolios for the user"""
    portfolios = Portfolio.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'portfolio/portfolio_list.html', {'portfolios': portfolios})


@login_required
def portfolio_detail(request, pk):
    """View portfolio details with holdings"""
    portfolio = get_object_or_404(Portfolio, pk=pk, user=request.user)
    holdings = Holding.objects.filter(portfolio=portfolio, quantity__gt=0).select_related('stock')
    transactions = Transaction.objects.filter(portfolio=portfolio).order_by('-created_at')[:20]

    return render(request, 'portfolio/portfolio_detail.html', {
        'portfolio': portfolio,
        'holdings': holdings,
        'transactions': transactions
    })


@login_required
def portfolio_create(request):
    """Create a new portfolio"""
    if request.method == 'POST':
        form = PortfolioCreateForm(request.POST)
        if form.is_valid():
            portfolio = form.save(commit=False)
            portfolio.user = request.user
            portfolio.current_cash = portfolio.initial_capital
            portfolio.save()
            messages.success(request, f'Portfolio "{portfolio.name}" created successfully!')
            return redirect('portfolio_detail', pk=portfolio.pk)
    else:
        form = PortfolioCreateForm()

    return render(request, 'portfolio/portfolio_create.html', {'form': form})
