from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/accounts/", include("accounts.api_urls")),
    path("api/workshop/", include("workshop.urls")),
    path("api/inventory/", include("inventory.urls")),
    path("api/billing/", include("billing.urls")),
    path("", include("accounts.urls")),
]