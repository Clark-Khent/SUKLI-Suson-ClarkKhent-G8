from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_http_methods

from .forms import ExpenseForm
from .models import Expense


def user_role_required(request):
    # The approved core flow is the personal USER expense workspace.
    # ADMINs retain their existing account-management dashboard.
    if request.user.role != 'USER':
        return HttpResponseForbidden('Expense tracking is available to USER accounts only.')
    return None


@login_required
@require_GET
def expense_list(request):
    denied = user_role_required(request)
    if denied:
        return denied
    expenses = Expense.objects.filter(user=request.user)
    total = expenses.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    return render(request, 'expenses/expense_list.html', {
        'expenses': expenses,
        'total': total,
        'expense_count': expenses.count(),
    })


@login_required
@require_http_methods(["GET", "POST"])
def expense_create(request):
    denied = user_role_required(request)
    if denied:
        return denied
    form = ExpenseForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        expense = form.save(commit=False)
        # Ownership is always set server-side, never accepted from the form.
        expense.user = request.user
        expense.save()
        messages.success(request, 'Expense recorded successfully.')
        return redirect('expenses:list')
    return render(request, 'expenses/expense_form.html', {
        'form': form,
        'heading': 'Record an expense',
        'button_label': 'Save expense',
    })


@login_required
@require_http_methods(["GET", "POST"])
def expense_update(request, pk):
    denied = user_role_required(request)
    if denied:
        return denied
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    form = ExpenseForm(request.POST or None, instance=expense)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Expense updated successfully.')
        return redirect('expenses:list')
    return render(request, 'expenses/expense_form.html', {
        'form': form,
        'heading': 'Edit expense',
        'button_label': 'Save changes',
    })


@login_required
@require_http_methods(["GET", "POST"])
def expense_delete(request, pk):
    denied = user_role_required(request)
    if denied:
        return denied
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    if request.method == 'POST':
        expense.delete()
        messages.success(request, 'Expense deleted successfully.')
        return redirect('expenses:list')
    return render(request, 'expenses/expense_confirm_delete.html', {
        'expense': expense,
    })
