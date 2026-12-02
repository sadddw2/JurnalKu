from rest_framework import serializers
from .models import Siswa, JurnalMengajar, LaporanSiswa


class SiswaSerializer(serializers.ModelSerializer):
    nama_kelas = serializers.CharField(
        source='kelas.nama_kelas',
        read_only=True
    )

    class Meta:
        model = Siswa
        fields = [
            'id',
            'nama',
            'nis',
            'kelas',
            'nama_kelas',
            'nama_ortu'
        ]


class JurnalSerializer(serializers.ModelSerializer):
    nama_mapel = serializers.CharField(
        source='mapel.nama_mapel',
        read_only=True
    )

    nama_kelas = serializers.CharField(
        source='kelas.nama_kelas',
        read_only=True
    )

    class Meta:
        model = JurnalMengajar
        fields = [
            'id',
            'tanggal',
            'nama_mapel',
            'nama_kelas',
            'topik',
            'kegiatan',
            'jumlah_hadir',
            'catatan'
        ]


class LaporanSerializer(serializers.ModelSerializer):
    nama_siswa = serializers.CharField(
        source='siswa.nama',
        read_only=True
    )

    nis = serializers.CharField(
        source='siswa.nis',
        read_only=True
    )

    nama_kelas = serializers.CharField(
        source='siswa.kelas.nama_kelas',
        read_only=True
    )

    class Meta:
        model = LaporanSiswa
        fields = [
            'id',
            'nama_siswa',
            'nis',
            'nama_kelas',
            'periode',
            'ringkasan',
            'status',
            'created_at'
        ]