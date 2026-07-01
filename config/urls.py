from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.core.urls')),
    path('accounts/', include(('apps.accounts.urls', 'accounts'), namespace='accounts')),
    path('companies/', include(('apps.companies.urls', 'companies'), namespace='companies')),
    path('dashboard/', include(('apps.dashboard.urls', 'dashboard'), namespace='dashboard')),
    path('orders/', include(('apps.orders.urls', 'orders'), namespace='orders')),
    path('expenses/', include(('apps.expenses.urls', 'expenses'), namespace='expenses')),
    path('treasury/', include(('apps.treasury.urls', 'treasury'), namespace='treasury')),
    path('products/', include(('apps.products.urls', 'products'), namespace='products')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
