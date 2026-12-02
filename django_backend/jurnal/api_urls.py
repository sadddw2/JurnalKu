
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .api_views import (
    SiswaViewSet,
    JurnalViewSet,
    LaporanViewSet,
    api_iot_aktivitas,
    api_iot_sesi,
)

from . import views


router = DefaultRouter()

router.register(
    r'siswa',
    SiswaViewSet,
    basename='api-siswa'
)

router.register(
    r'jurnal',
    JurnalViewSet,
    basename='api-jurnal'
)

router.register(
    r'laporan',
    LaporanViewSet,
    basename='api-laporan'
)


urlpatterns = [
    # Login Android
    path('login/', views.api_login, name='api_login'),

    # Data siswa, jurnal, dan laporan
    path('', include(router.urls)),

    # Data IoT
    path(
        'iot/aktivitas/',
        api_iot_aktivitas,
        name='api_iot_aktivitas'
    ),

    path(
        'iot/sesi/',
        api_iot_sesi,
        name='api_iot_sesi'
    ),
]
