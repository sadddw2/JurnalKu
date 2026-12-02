
from django.db import transaction, connection
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.http import require_GET

from rest_framework import viewsets, status
from rest_framework.permissions import BasePermission
from rest_framework.response import Response

from .models import (
    Siswa,
    JurnalMengajar,
    LaporanSiswa,
    LaporanOrangTua,
    OrangTuaSiswa,
)

from .serializers import (
    SiswaSerializer,
    JurnalSerializer,
    LaporanSerializer,
)

from .views import get_guru_login


# =====================================================
# PERMISSION GURU
# =====================================================

class IsGuruPermission(BasePermission):
    """
    Hanya guru yang sudah login yang boleh mengakses API.
    """

    def has_permission(self, request, view):
        return get_guru_login(request) is not None


# =====================================================
# API SISWA
# =====================================================

class SiswaViewSet(viewsets.ModelViewSet):
    serializer_class = SiswaSerializer
    permission_classes = [IsGuruPermission]

    queryset = (
        Siswa.objects
        .select_related('kelas')
        .all()
        .order_by('nama')
    )

    def destroy(self, request, *args, **kwargs):
        siswa = self.get_object()
        siswa_id = siswa.id

        try:
            with transaction.atomic():

                laporan_ids = list(
                    LaporanSiswa.objects.filter(
                        siswa_id=siswa_id
                    ).values_list('id', flat=True)
                )

                # Hapus laporan orang tua yang terkait
                LaporanOrangTua.objects.filter(
                    Q(laporan_id__in=laporan_ids) |
                    Q(siswa_id=siswa_id)
                ).delete()

                # Hapus laporan siswa
                LaporanSiswa.objects.filter(
                    siswa_id=siswa_id
                ).delete()

                # Hapus relasi orang tua dan siswa
                OrangTuaSiswa.objects.filter(
                    siswa_id=siswa_id
                ).delete()

                # Hapus data siswa
                siswa.delete()

            return Response(
                {
                    'detail': 'Data siswa dan laporan terkait berhasil dihapus.',
                    'siswa_id': siswa_id,
                    'laporan_dihapus': len(laporan_ids),
                },
                status=status.HTTP_200_OK
            )

        except Exception:
            return Response(
                {
                    'detail': 'Gagal menghapus data siswa.',
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


# =====================================================
# API JURNAL
# =====================================================

class JurnalViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = JurnalSerializer
    permission_classes = [IsGuruPermission]

    def get_queryset(self):
        guru = get_guru_login(self.request)

        if guru is None:
            return JurnalMengajar.objects.none()

        return (
            JurnalMengajar.objects
            .filter(guru_id=guru.id)
            .select_related('mapel', 'kelas')
            .order_by('-tanggal', '-id')
        )


# =====================================================
# API LAPORAN
# =====================================================

class LaporanViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = LaporanSerializer
    permission_classes = [IsGuruPermission]

    def get_queryset(self):
        guru = get_guru_login(self.request)

        if guru is None:
            return LaporanSiswa.objects.none()

        return (
            LaporanSiswa.objects
            .filter(guru_id=guru.id)
            .select_related('siswa', 'siswa__kelas')
            .order_by('-created_at', '-id')
        )


# =====================================================
# API HASIL IOT - AKTIVITAS
# =====================================================

@require_GET
def api_iot_aktivitas(request):

    guru = get_guru_login(request)

    if guru is None:
        return JsonResponse(
            {
                'success': False,
                'message': 'Login guru diperlukan.'
            },
            status=403
        )

    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT
                a.id,
                a.aktivitas,
                DATE_FORMAT(
                    a.waktu,
                    '%%d/%%m/%%Y %%H:%%i'
                ) AS waktu,
                a.perangkat_id,
                a.sumber,
                k.nama_kelas,
                m.nama_mapel
            FROM iot_smart_journal_activity a
            LEFT JOIN kelas k ON k.id = a.kelas_id
            LEFT JOIN mata_pelajaran m ON m.id = a.mapel_id
            WHERE a.guru_id = %s
            ORDER BY a.waktu DESC, a.id DESC
        """, [guru.id])

        kolom = [col[0] for col in cursor.description]
        data = [
            dict(zip(kolom, row))
            for row in cursor.fetchall()
        ]

    return JsonResponse(data, safe=False)


# =====================================================
# API HASIL IOT - SESI
# =====================================================

@require_GET
def api_iot_sesi(request):

    guru = get_guru_login(request)

    if guru is None:
        return JsonResponse(
            {
                'success': False,
                'message': 'Login guru diperlukan.'
            },
            status=403
        )

    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT
                s.id,
                DATE_FORMAT(
                    s.mulai_pada,
                    '%%d/%%m/%%Y'
                ) AS tanggal,
                m.nama_mapel AS sesi,
                k.nama_kelas,
                CASE
                    WHEN s.selesai_pada IS NULL THEN NULL
                    ELSE TIMESTAMPDIFF(
                        MINUTE,
                        s.mulai_pada,
                        s.selesai_pada
                    )
                END AS durasi,
                s.status
            FROM iot_smart_journal_session s
            LEFT JOIN kelas k ON k.id = s.kelas_id
            LEFT JOIN mata_pelajaran m ON m.id = s.mapel_id
            WHERE s.guru_id = %s
            ORDER BY s.mulai_pada DESC, s.id DESC
        """, [guru.id])

        kolom = [col[0] for col in cursor.description]
        data = [
            dict(zip(kolom, row))
            for row in cursor.fetchall()
        ]

    return JsonResponse(data, safe=False)
