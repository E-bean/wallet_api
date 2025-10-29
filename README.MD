## Wallet API
REST‑API для управления кошельками и денежными операциями.

### Описание
Проект реализует API для депозитов и снятия средств отслеживания баланса кошелька.
Проект сделан в качестве тестового задания.

### Основные технологии:
Django 5.2.7;
Django REST Framework;
PostgreSQL;
Docker + docker‑compose.

### Установка и запуск
1. Предварительные требования
Убедитесь, что установлены:

Python 3.10+;

Docker и docker‑compose;

git (для клонирования).

2. Клонирование репозитория
```
git clone https://E-bean/wallet-api.git
cd wallet-api
```
3. Сборка и запуск контейнеров
```
docker-compose up -d --build
```
4. Применение миграций
```
docker-compose exec web python manage.py migrate
```

### API‑эндпоинты

GET /api/v1/wallets/{uuid}/ — получить баланс кошелька;

POST /api/v1/wallets/{uuid}/operation/ — выполнить операцию (депозит/снятие).

Пример тела для операции:
```
{
  "operation_type": "DEPOSIT",
  "amount": "500.00"
}
```
### Рекомендации для продакшена
Не используйте DEBUG=True — отключите в продакшене.
Настройте ALLOWED_HOSTS
