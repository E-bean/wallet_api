from decimal import Decimal

from rest_framework import serializers

from transactions.models import Operation, Wallet


class WalletSerializer(serializers.ModelSerializer):
    """
    Сериализатор для модели Wallet.
    Преобразует модель в JSON и обратно.
    """
    balance = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        coerce_to_string=True
    )
    wallet_id = serializers.UUIDField(source='id', read_only=True)

    class Meta:
        model = Wallet
        fields = [
            'wallet_id',
            'balance',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class OperationRequestSerializer(serializers.Serializer):
    """
    Сериализатор для валидации входящих данных операции.
    Не привязан к модели — только валидация входных параметров.
    """
    OPERATION_TYPES = [
        'DEPOSIT',
        'WITHDRAW'
    ]

    operation_type = serializers.ChoiceField(
        choices=OPERATION_TYPES,
        help_text='Тип операции: DEPOSIT или WITHDRAW'
    )
    amount = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=Decimal('0.01'),
        help_text='Сумма операции (положительное число)'
    )

    def validate(self, data):
        """
        Дополнительная валидация на уровне объекта.
        Например, можно добавить проверку бизнес‑правил.
        """
        operation_type = data['operation_type']
        amount = data['amount']

        # Логическая проверка: сумма должна быть разумной
        if amount > Decimal('1000000'):
            raise serializers.ValidationError({
                'amount': 'Сумма операции слишком велика.'
            })

        return data



class OperationResponseSerializer(serializers.Serializer):
    """
    Сериализатор для ответа после выполнения операции.
    Формирует структурированный ответ клиенту.
    """
    wallet_id = serializers.UUIDField()
    operation_type = serializers.CharField()
    amount = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        coerce_to_string=True
    )
    balance_after = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        coerce_to_string=True
    )
    timestamp = serializers.DateTimeField(
        source='created_at',
        read_only=True
    )
