import json

from django.core.exceptions import ValidationError
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from transactions.models import Operation, Wallet
from transactions.serializers import (OperationRequestSerializer,
                                      OperationResponseSerializer,
                                      WalletSerializer)


class WalletDetailView(APIView):
    def get(self, request, wallet_uuid):
        wallet = get_object_or_404(Wallet, id=wallet_uuid)
        serializer = WalletSerializer(wallet)
        return Response(serializer.data, status=status.HTTP_200_OK)


class WalletOperationView(APIView):
    @transaction.atomic
    def post(self, request, wallet_uuid):
        try:
            operation_serializer = OperationRequestSerializer(data=request.data)
            if not operation_serializer.is_valid():
                return Response(
                    operation_serializer.errors,
                    status=status.HTTP_400_BAD_REQUEST
                )

            validated_data = operation_serializer.validated_data
            operation_type = validated_data['operation_type']
            amount = validated_data['amount']

            wallet = Wallet.objects.select_for_update().get(id=wallet_uuid)

            if operation_type == 'WITHDRAW' and wallet.balance < amount:
                return JsonResponse(
                    {'error': 'Insufficient funds.'},
                    status=400
                )

            if operation_type == 'DEPOSIT':
                wallet.balance += amount
            else:
                wallet.balance -= amount

            wallet.save()

            operation = Operation.objects.create(
                wallet=wallet,
                operation_type=operation_type,
                amount=amount
            )

            response_data = {
                'wallet_id': wallet.id,
                'operation_type': operation_type,
                'amount': amount,
                'balance_after': wallet.balance,
                'timestamp': operation.created_at
            }
            response_serializer = OperationResponseSerializer(response_data)

            return JsonResponse(response_serializer.data, status=200)

        except Wallet.DoesNotExist:
            return JsonResponse({'error': 'Wallet not found.'}, status=404)

        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON.'}, status=400)

        except ValidationError as e:
            return JsonResponse({'errors': e.detail}, status=400)
