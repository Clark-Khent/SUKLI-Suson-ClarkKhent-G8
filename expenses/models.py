from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class Expense(models.Model):
    """A purchase recorded by a SUKLI account holder."""

    class Category(models.TextChoices):
        FOOD = 'FOOD', 'Food & Drinks'
        TRANSPORT = 'TRANSPORT', 'Transportation'
        SCHOOL = 'SCHOOL', 'School & Education'
        SHOPPING = 'SHOPPING', 'Shopping'
        BILLS = 'BILLS', 'Bills & Utilities'
        HEALTH = 'HEALTH', 'Health'
        OTHER = 'OTHER', 'Other'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='expenses',
    )
    title = models.CharField(max_length=120)
    category = models.CharField(max_length=20, choices=Category.choices)
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
    )
    expense_date = models.DateField(default=timezone.localdate)
    notes = models.TextField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-expense_date', '-created_at']
        constraints = [
            models.CheckConstraint(
                condition=models.Q(amount__gt=0),
                name='expense_amount_positive',
            ),
        ]

    def __str__(self):
        return f'{self.title} - PHP {self.amount}'
