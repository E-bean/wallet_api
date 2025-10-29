from django.urls import path

from . import views

app_name = 'transactions'

urlpatterns = [
    path(
        'wallets/<uuid:wallet_uuid>/operation/',
        views.WalletOperationView.as_view(),
        name='wallet-operation'
    ),
    path(
        'wallets/<uuid:wallet_uuid>/',
        views.WalletDetailView.as_view(),
        name='wallet-detail'
    ),
]
