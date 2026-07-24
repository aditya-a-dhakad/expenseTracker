from rest_framework import serializers
from .models import Transaction

class TransactionSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True, default='Uncategorized')

    class Meta:
        model = Transaction
        fields = ['id', 'amount', 'merchant_name', 'category_name', 'transaction_date']