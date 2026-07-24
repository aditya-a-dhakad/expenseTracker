from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Sum
from .models import Transaction
from .serializers import TransactionSerializer
from .services import parse_and_log_message

class WebhookView(APIView):
    def post(self, request):
        # Parses JSON payload typical of API Gateways / Webhook relays
        sender = request.data.get('From', '')
        body = request.data.get('Body', '')

        if not sender or not body:
            return Response({"error": "Missing From or Body payload."}, status=status.HTTP_400_BAD_REQUEST)

        # Sanitize Twilio's "whatsapp:+123456789" format
        whatsapp_number = sender.replace('whatsapp:', '').strip()
        
        # Pass to processing engine
        reply_text = parse_and_log_message(whatsapp_number, body)

        return Response({"reply": reply_text}, status=status.HTTP_200_OK)

class TransactionListView(APIView):
    def get(self, request):
        transactions = Transaction.objects.all().order_by('-transaction_date')
        serializer = TransactionSerializer(transactions, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

class TransactionDetailView(APIView):
    def delete(self, request, pk):
        try:
            transaction = Transaction.objects.get(pk=pk)
            transaction.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except Transaction.DoesNotExist:
            return Response({"error": "Transaction not found."}, status=status.HTTP_404_NOT_FOUND)

class SummaryView(APIView):
    def get(self, request):
        # Database-level Group By Category Name
        summary = Transaction.objects.values('category__name') \
                                     .annotate(total=Sum('amount')) \
                                     .order_by('-total')
                                     
        data = [
            {
                "category": item['category__name'] or "Uncategorized",
                "total": float(item['total'] or 0)
            }
            for item in summary
        ]
        return Response(data, status=status.HTTP_200_OK)