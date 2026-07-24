"""
URL configuration for mytracker project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from myexpenses.views import WebhookView, TransactionListView, TransactionDetailView, SummaryView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/webhook/whatsapp/', WebhookView.as_view(), name='webhook-whatsapp'),
    path('api/v1/transactions/', TransactionListView.as_view(), name='transaction-list'),
    path('api/v1/transactions/<uuid:pk>/', TransactionDetailView.as_view(), name='transaction-detail'),
    path('api/v1/summary/', SummaryView.as_view(), name='transaction-summary'),
]