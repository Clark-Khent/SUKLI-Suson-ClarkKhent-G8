from decimal import Decimal

from django import forms
from django.utils import timezone

from .models import Expense


class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ['title', 'category', 'amount', 'expense_date', 'notes']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'e.g. Lunch at the canteen'}),
            'amount': forms.NumberInput(attrs={'step': '0.01', 'min': '0.01', 'placeholder': '0.00'}),
            'expense_date': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Optional notes'}),
        }

    def clean_title(self):
        title = self.cleaned_data['title'].strip()
        if not title:
            raise forms.ValidationError('Enter what you purchased.')
        return title

    def clean_amount(self):
        amount = self.cleaned_data['amount']
        if amount is None or amount < Decimal('0.01'):
            raise forms.ValidationError('Amount must be at least ₱0.01.')
        return amount

    def clean_expense_date(self):
        date = self.cleaned_data['expense_date']
        if date and date > timezone.localdate():
            raise forms.ValidationError('Expense date cannot be in the future.')
        return date
