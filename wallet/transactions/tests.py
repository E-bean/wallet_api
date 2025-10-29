from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from decimal import Decimal
import uuid
from .models import Wallet, Operation


class WalletAPITests(TestCase):
    """Тесты для API кошельков."""

    def setUp(self):
        """Подготовка данных перед каждым тестом."""
        self.client = Client()
        # Создаём тестовый кошелёк
        self.wallet = Wallet.objects.create(
            balance=Decimal('1000.00')
        )
        self.wallet_uuid = self.wallet.id

    def test_get_wallet_balance(self):
        """Тест получения баланса кошелька."""
        url = reverse('transactions:wallet-detail', kwargs={'wallet_uuid': self.wallet_uuid})
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertJSONEqual(response.content, {
            'wallet_id': str(self.wallet_uuid),
            'balance': '1000.00',
            'created_at': self.wallet.created_at.isoformat().replace('+00:00', 'Z'),
            'updated_at': self.wallet.updated_at.isoformat().replace('+00:00', 'Z')
        })

    def test_get_wallet_not_found(self):
        """Тест получения несуществующего кошелька."""
        non_existent_uuid = uuid.uuid4()
        url = reverse('transactions:wallet-detail', kwargs={'wallet_uuid': non_existent_uuid})
        response = self.client.get(url)

        self.assertEqual(response.status_code, 404)

    def test_deposit_operation(self):
        """Тест операции депозита."""
        url = reverse('transactions:wallet-operation', kwargs={'wallet_uuid': self.wallet_uuid})
        data = {
            'operation_type': 'DEPOSIT',
            'amount': '500.00'
        }
        response = self.client.post(url, data, content_type='application/json')

        self.assertEqual(response.status_code, 200)

        # Получаем созданную операцию
        operation = Operation.objects.first()
        self.assertEqual(operation.operation_type, 'DEPOSIT')
        self.assertEqual(operation.amount, Decimal('500.00'))

        # Проверяем ответ API
        expected_response = {
            'wallet_id': str(self.wallet_uuid),
            'operation_type': 'DEPOSIT',
            'amount': '500.00',
            'balance_after': '1500.00'
        }
        self.assertJSONEqual(response.content, expected_response)

    def test_withdraw_operation(self):
        """Тест операции снятия."""
        url = reverse('transactions:wallet-operation', kwargs={'wallet_uuid': self.wallet_uuid})
        data = {
            'operation_type': 'WITHDRAW',
            'amount': '300.00'
        }
        response = self.client.post(url, data, content_type='application/json')

        self.assertEqual(response.status_code, 200)

        # Проверяем обновлённый баланс
        wallet = Wallet.objects.get(id=self.wallet_uuid)
        self.assertEqual(wallet.balance, Decimal('700.00'))

        # Проверяем создание записи об операции
        operation = Operation.objects.first()
        self.assertEqual(operation.operation_type, 'WITHDRAW')
        self.assertEqual(operation.amount, Decimal('300.00'))

    def test_withdraw_insufficient_funds(self):
        """Тест снятия при недостаточном балансе."""
        url = reverse('transactions:wallet-operation', kwargs={'wallet_uuid': self.wallet_uuid})
        data = {
            'operation_type': 'WITHDRAW',
            'amount': '1500.00'  # Больше, чем есть на счету
        }
        response = self.client.post(url, data, content_type='application/json')

        self.assertEqual(response.status_code, 400)
        self.assertJSONEqual(response.content, {'error': 'Insufficient funds.'})

        # Баланс не должен измениться
        wallet = Wallet.objects.get(id=self.wallet_uuid)
        self.assertEqual(wallet.balance, Decimal('1000.00'))

    def test_invalid_operation_type(self):
        """Тест неверного типа операции."""
        url = reverse('transactions:wallet-operation', kwargs={'wallet_uuid': self.wallet_uuid})
        data = {'operation_type': 'INVALID', 'amount': '100.00'}
        response = self.client.post(url, data, content_type='application/json')

        self.assertEqual(response.status_code, 400)
        expected_error = {'operation_type': ['"INVALID" is not a valid choice.']}
        self.assertJSONEqual(response.content, expected_error)


    def test_invalid_amount(self):
        """Тест неверной суммы (отрицательная, нулевая, не число)."""
        url = reverse('transactions:wallet-operation', kwargs={'wallet_uuid': self.wallet_uuid})

        # Отрицательная сумма
        data = {'operation_type': 'DEPOSIT', 'amount': '-100.00'}
        response = self.client.post(url, data, content_type='application/json')
        self.assertEqual(response.status_code, 400)

        # Нулевая сумма
        data = {'operation_type': 'DEPOSIT', 'amount': '0.00'}
        response = self.client.post(url, data, content_type='application/json')
        self.assertEqual(response.status_code, 400)

        # Не число
        data = {'operation_type': 'DEPOSIT', 'amount': 'abc'}
        response = self.client.post(url, data, content_type='application/json')
        self.assertEqual(response.status_code, 400)

    def test_missing_required_fields(self):
        """Тест отсутствия обязательных полей."""
        url = reverse('transactions:wallet-operation', kwargs={'wallet_uuid': self.wallet_uuid})

        # Нет operation_type
        data = {'amount': '100.00'}
        response = self.client.post(url, data, content_type='application/json')
        self.assertEqual(response.status_code, 400)

        # Нет amount
        data = {'operation_type': 'DEPOSIT'}
        response = self.client.post(url, data, content_type='application/json')
        self.assertEqual(response.status_code, 400)

    def test_invalid_json(self):
        """Тест некорректного JSON."""
        url = reverse('transactions:wallet-operation', kwargs={'wallet_uuid': self.wallet_uuid})
        response = self.client.post(url, 'не JSON', content_type='application/json')

        self.assertEqual(response.status_code, 400)
        # Проверяем, что ответ содержит ключ 'detail' и ожидаемое сообщение
        self.assertIn('detail', response.json())
        self.assertIn('JSON parse error', response.json()['detail'])
