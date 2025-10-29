import uuid

from django.core.validators import MinValueValidator
from django.db import models


class Wallet(models.Model):
    """
    Модель кошелька пользователя.
    """
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name='ID кошелька'
    )
    balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        verbose_name='Баланс'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата обновления'
    )

    class Meta:
        db_table = 'wallets'
        verbose_name = 'Кошелёк'
        verbose_name_plural = 'Кошельки'
        indexes = [
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return str(self.id)


class Operation(models.Model):
    """
    Модель операции по кошельку (депозит/снятие).
    """
    OPERATION_TYPES = [
        ('DEPOSIT', 'Депозит'),
        ('WITHDRAW', 'Снятие'),
    ]

    id = models.AutoField(primary_key=True)
    wallet = models.ForeignKey(
        Wallet,
        on_delete=models.CASCADE,
        related_name='operations',
        verbose_name='Кошелёк'
    )
    operation_type = models.CharField(
        max_length=10,
        choices=OPERATION_TYPES,
        verbose_name='Тип операции'
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name='Сумма'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата операции'
    )

    class Meta:
        db_table = 'operations'
        verbose_name = 'Операция'
        verbose_name_plural = 'Операции'
        indexes = [
            models.Index(fields=['wallet', 'created_at']),
            models.Index(fields=['operation_type']),
        ]

    def __str__(self):
        return f'{self.operation_type} {self.amount}'
