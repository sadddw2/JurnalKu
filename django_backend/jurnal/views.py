import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from functools import wraps
from io import BytesIO
from django.db import transaction, IntegrityError
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.hashers import check_password
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST
from django.db import transaction
from django.db.models import Sum
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.template.loader import render_to_string
from django.http import HttpResponse
from django.utils.decorators import method_decorator
from xhtml2pdf import pisa
from django.views import View
from .models import (
    Users,
    GuruProfiles,
    JurnalMengajar,
    LaporanSiswa,
    LaporanOrangTua,
    Siswa,
    Kelas,
    MataPelajaran,
)

from iot.models import (
    SmartJournalSession,
    SmartJournalActivity,
)
# ==========================================
# CEK ROLE PENGGUNA
# ==========================================
# ==========================================
# CEK ROLE PENGGUNA
# ==========================================
def role_required(role):

    def decorator(view_func):

        @wraps(view_func)
        def wrapper(request, *args, **kwargs):

            if not request.session.get('is_logged_in'):
                return redirect('login')

            if request.session.get('role') != role:

                messages.error(
                    request,
                    'Kamu tidak memiliki akses ke halaman tersebut.'
                )

                return redirect('dashboard')

            user_id = request.session.get('user_id')

            user = Users.objects.filter(
                id=user_id,
                role=role
            ).first()

            if not user or not user.is_active:

                request.session.flush()

                messages.error(
                    request,
                    'Akun kamu tidak aktif atau tidak ditemukan.'
                )

                return redirect('login')

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator

# ==========================================
# HELPER PROFIL GURU
# ==========================================
def get_guru_login(request):

    return GuruProfiles.objects.filter(
        user_id=request.session.get('user_id')
    ).first()


# ==========================================
# REDIRECT BERDASARKAN ROLE
# ==========================================
# ==========================================
# REDIRECT BERDASARKAN ROLE
# ==========================================
def redirect_by_role(role):

    if role == 'admin':
        return redirect('dashboard_admin')

    elif role == 'guru':
        return redirect('dashboard_guru')

    elif role == 'orang_tua':
        return redirect('dashboard_orang_tua')

    return redirect('login')


# ==========================================
# LOGIN
# ==========================================
@never_cache
def login_view(request):

    if request.session.get('is_logged_in'):
        return redirect('dashboard')

    if request.method == 'POST':

        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        role_pilihan = request.POST.get('role', '')

        if role_pilihan not in ['admin', 'guru', 'orang_tua']:

            messages.error(
                request,
                'Silakan pilih role yang valid.'
            )

            return redirect('login')

        try:

            user = Users.objects.get(email=email)

            if user.password.startswith(
                ('pbkdf2_sha256$', 'argon2$', 'bcrypt$', 'bcrypt_sha256$')
            ):

                password_valid = check_password(
                    password,
                    user.password
                )

            else:

                password_valid = password == user.password

            if not password_valid:

                messages.error(
                    request,
                    'Email atau password salah.'
                )

                return redirect('login')

            if user.role != role_pilihan:

                messages.error(
                    request,
                    'Role yang dipilih tidak sesuai dengan akun Anda.'
                )

                return redirect('login')

            if user.role not in ['admin', 'guru', 'orang_tua']:

                messages.error(
                    request,
                    'Role akun tidak dikenali.'
                )

                return redirect('login')

            if not user.is_active:

                messages.error(
                    request,
                    'Akun Anda telah dinonaktifkan oleh admin.'
                )

                return redirect('login')

            request.session.flush()

            request.session['is_logged_in'] = True
            request.session['user_id'] = user.id
            request.session['nama'] = user.nama
            request.session['email'] = user.email
            request.session['role'] = user.role

            return redirect_by_role(user.role)

        except Users.DoesNotExist:

            messages.error(
                request,
                'Email atau password salah.'
            )

            return redirect('login')

    return render(
        request,
        'jurnal/login.html'
    )


# ==========================================
# DASHBOARD REDIRECT
# ==========================================
@never_cache
def dashboard(request):

    if not request.session.get('is_logged_in'):
        return redirect('login')

    role = request.session.get('role')

    if role == 'guru':

        user = Users.objects.filter(
            id=request.session.get('user_id'),
            role='guru'
        ).first()

        if not user or not user.is_active:

            request.session.flush()

            messages.error(
                request,
                'Akun guru kamu telah dinonaktifkan oleh admin.'
            )

            return redirect('login')

    return redirect_by_role(role)


# ==========================================
# DASHBOARD ADMIN
# ==========================================
@never_cache
@role_required('admin')
def dashboard_admin(request):

    rekap_jurnal = (
        JurnalMengajar.objects
        .select_related(
            'guru__user',
            'mapel',
            'kelas'
        )
        .order_by('-tanggal')[:10]
    )

    context = {
        'nama': request.session.get('nama'),

        'totalGuru': Users.objects.filter(
            role='guru',
            is_active=True
        ).count(),

        'totalSiswa': Siswa.objects.count(),

        'totalJurnal': JurnalMengajar.objects.count(),

        'totalLaporan': LaporanSiswa.objects.count(),

        'rekapJurnal': rekap_jurnal,
    }

    return render(
        request,
        'jurnal/dashboard/admin/dashboard_admin.html',
        context
    )


# ==========================================
# DASHBOARD GURU
# ==========================================

# ==========================================
# DASHBOARD GURU
# ==========================================


# ==========================================
# DASHBOARD GURU
# ==========================================


# ==========================================
# DASHBOARD GURU
# ==========================================

@never_cache
@role_required('guru')
def dashboard_guru(request):

    guru = get_guru_login(request)

    # ==========================================
    # CEK PROFIL GURU
    # ==========================================

    if not guru:

        messages.error(
            request,
            'Profil guru belum ditemukan. Silakan hubungi admin.'
        )

        return render(
            request,
            'jurnal/dashboard/guru/dashboard_guru.html',
            {
                'nama': request.session.get('nama'),
                'totalJurnal': 0,
                'totalSiswa': 0,
                'totalLaporan': 0,
                'totalTerkirim': 0,
                'riwayatJurnal': [],
                'aktivitasHariIni': [],
                'hasilSesiSmartJournal': [],
            }
        )

    # ==========================================
    # 1. RINGKASAN DASHBOARD
    # ==========================================

    total_jurnal = JurnalMengajar.objects.filter(
        guru_id=guru.id
    ).count()

    total_siswa = Siswa.objects.count()

    total_laporan = LaporanSiswa.objects.filter(
        guru_id=guru.id
    ).count()

    total_terkirim = LaporanSiswa.objects.filter(
        guru_id=guru.id,
        status__iexact='Online'
    ).count()

    # ==========================================
    # 2. RIWAYAT JURNAL MENGAJAR
    # ==========================================

    jurnal = (
        JurnalMengajar.objects
        .filter(guru_id=guru.id)
        .select_related('mapel', 'kelas')
        .order_by('-tanggal', '-id')[:10]
    )

    riwayat_jurnal = []

    for item in jurnal:

        riwayat_jurnal.append({

            'tanggal': item.tanggal,

            'nama_mapel': (
                item.mapel.nama_mapel
                if item.mapel else '-'
            ),

            'nama_kelas': (
                item.kelas.nama_kelas
                if item.kelas else '-'
            ),

            'topik': item.topik or '-',

            'kegiatan': item.kegiatan or '-',

            'jumlah_hadir': item.jumlah_hadir or 0,

        })

    # ==========================================
    # 3. AKTIVITAS SMART JOURNAL HARI INI
    # ==========================================

    hari_ini = timezone.localdate()

    aktivitas_queryset = (
        SmartJournalActivity.objects
        .filter(
            guru_id=guru.id,
            waktu__date=hari_ini
        )
        .order_by('-waktu')
    )

    # Ambil ID kelas
    kelas_ids = {
        value
        for value in aktivitas_queryset.values_list(
            'kelas_id',
            flat=True
        )
        if value is not None
    }

    # Ambil ID mata pelajaran
    mapel_ids = {
        value
        for value in aktivitas_queryset.values_list(
            'mapel_id',
            flat=True
        )
        if value is not None
    }

    # Ambil data kelas dan mata pelajaran
    data_kelas = Kelas.objects.in_bulk(kelas_ids)

    data_mapel = MataPelajaran.objects.in_bulk(mapel_ids)

    aktivitas_hari_ini = []

    for aktivitas in aktivitas_queryset:

        kelas_obj = data_kelas.get(
            aktivitas.kelas_id
        )

        mapel_obj = data_mapel.get(
            aktivitas.mapel_id
        )

        aktivitas_hari_ini.append({

    'id': aktivitas.id,

    'aktivitas': aktivitas.get_aktivitas_display(),

    'kelas': (
        kelas_obj.nama_kelas
        if kelas_obj else '-'
    ),

    'mapel': (
        mapel_obj.nama_mapel
        if mapel_obj else '-'
    ),

    'perangkat_id': aktivitas.perangkat_id,

    'waktu': aktivitas.waktu,

})

    # ==========================================
    # 4. RIWAYAT SESI SMART JOURNAL
    # ==========================================

    sesi_smart_journal = list(
        SmartJournalSession.objects
        .filter(guru_id=guru.id)
        .order_by('-mulai_pada')[:10]
    )

    # Ambil ID kelas dari sesi
    kelas_sesi_ids = {
        sesi.kelas_id
        for sesi in sesi_smart_journal
        if sesi.kelas_id is not None
    }

    # Ambil ID mata pelajaran dari sesi
    mapel_sesi_ids = {
        sesi.mapel_id
        for sesi in sesi_smart_journal
        if sesi.mapel_id is not None
    }

    # Ambil data kelas dan mata pelajaran
    data_kelas_sesi = Kelas.objects.in_bulk(
        kelas_sesi_ids
    )

    data_mapel_sesi = MataPelajaran.objects.in_bulk(
        mapel_sesi_ids
    )

    hasil_sesi_smart_journal = []

    waktu_sekarang = timezone.now()

    for sesi in sesi_smart_journal:

        kelas_obj = data_kelas_sesi.get(
            sesi.kelas_id
        )

        mapel_obj = data_mapel_sesi.get(
            sesi.mapel_id
        )

        # Hitung durasi sesi
        waktu_selesai = (
            sesi.selesai_pada
            if sesi.selesai_pada
            else waktu_sekarang
        )

        selisih = waktu_selesai - sesi.mulai_pada

        total_detik = max(
            0,
            int(selisih.total_seconds())
        )

        jam = total_detik // 3600

        menit = (total_detik % 3600) // 60

        if jam > 0:

            durasi = f'{jam} jam {menit} menit'

        else:

            durasi = f'{menit} menit'

        hasil_sesi_smart_journal.append({

            'sesi': sesi,

            'nama_kelas': (
                kelas_obj.nama_kelas
                if kelas_obj else '-'
            ),

            'nama_mapel': (
                mapel_obj.nama_mapel
                if mapel_obj else '-'
            ),

            'durasi': durasi,

        })

    # ==========================================
    # 5. CONTEXT DASHBOARD
    # ==========================================

    context = {

        'nama': request.session.get('nama'),

        # Ringkasan dashboard
        'totalJurnal': total_jurnal,

        'totalSiswa': total_siswa,

        'totalLaporan': total_laporan,

        'totalTerkirim': total_terkirim,

        # Tabel riwayat jurnal mengajar
        'riwayatJurnal': riwayat_jurnal,

        # Tabel aktivitas Smart Journal hari ini
        'aktivitasHariIni': aktivitas_hari_ini,

        # Tabel riwayat sesi Smart Journal
        'hasilSesiSmartJournal': hasil_sesi_smart_journal,

    }

    return render(
        request,
        'jurnal/dashboard/guru/dashboard_guru.html',
        context
    )



# ==========================================
# DASHBOARD ORANG TUA
# ==========================================
# ==========================================
# DASHBOARD ORANG TUA
# ==========================================
@never_cache
@role_required('orang_tua')
def dashboard_orang_tua(request):

    nama_ortu = request.session.get('nama', 'Orang Tua')

    # Cari laporan yang sudah dikirim kepada orang tua
    data_laporan = (
        LaporanOrangTua.objects
        .select_related(
            'laporan',
            'laporan__siswa',
            'laporan__guru__user'
        )
        .filter(nama_ortu=nama_ortu)
        .order_by('-tanggal_kirim')
    )

    laporan = []

    daftar_siswa = set()

    for item in data_laporan:

        laporan_siswa = item.laporan

        if not laporan_siswa:
            continue

        siswa = laporan_siswa.siswa

        if not siswa:
            continue

        daftar_siswa.add(siswa.id)

        laporan.append({
            'id': laporan_siswa.id,
            'nama_siswa': siswa.nama,
            'periode': laporan_siswa.periode,
            'ringkasan': laporan_siswa.ringkasan,
            'tanggal_kirim': item.tanggal_kirim,
        })

    context = {
        'nama': nama_ortu,
        'totalAnak': len(daftar_siswa),
        'totalLaporan': len(laporan),
        'totalTerkirim': len(laporan),
        'laporan': laporan,
    }

    return render(
        request,
        'jurnal/dashboard/orang_tua/dashboard_orangtua.html',
        context
    )


# ==========================================
# LOGOUT
# ==========================================
@never_cache
def logout_view(request):

    request.session.flush()

    response = redirect('login')

    response['Cache-Control'] = (
        'no-cache, no-store, must-revalidate, max-age=0'
    )

    response['Pragma'] = 'no-cache'
    response['Expires'] = '0'

    return response


# ==========================================
# BERANDA
# ==========================================
def beranda_view(request):

    return render(
        request,
        'jurnal/beranda.html'
    )


# ==========================================
# TENTANG
# ==========================================
def tentang_view(request):

    return render(
        request,
        'jurnal/tentang.html'
    )


# ==========================================
# DATA GURU ADMIN
# ==========================================
@never_cache
@role_required('admin')
def data_guru(request):

    data_guru = (
        GuruProfiles.objects
        .select_related('user')
        .filter(user__is_active=True)
        .order_by('id')
    )

    return render(
        request,
        'jurnal/dashboard/admin/data_guru.html',
        {
            'nama': request.session.get('nama'),
            'dataGuru': data_guru,
            'totalGuru': data_guru.count(),
        }
    )


# ==========================================
# TAMBAH GURU ADMIN
# ==========================================
@never_cache
@role_required('admin')
def tambah_guru(request):

    if request.method == 'POST':

        nama = request.POST.get('nama', '').strip()
        email = request.POST.get('email', '').strip()
        nip = request.POST.get('nip', '').strip()
        password = request.POST.get('password', '')

        if not nama or not email or not nip or not password:

            messages.error(
                request,
                'Semua kolom wajib diisi.'
            )

            return render(
                request,
                'jurnal/dashboard/admin/tambah_guru.html'
            )

        if Users.objects.filter(email=email).exists():

            messages.error(
                request,
                'Email sudah terdaftar.'
            )

            return render(
                request,
                'jurnal/dashboard/admin/tambah_guru.html'
            )

        if GuruProfiles.objects.filter(nip=nip).exists():

            messages.error(
                request,
                'NIP sudah terdaftar.'
            )

            return render(
                request,
                'jurnal/dashboard/admin/tambah_guru.html'
            )

        try:

            waktu_sekarang = timezone.now()

            with transaction.atomic():

                user = Users.objects.create(
                    nama=nama,
                    email=email,
                    password=password,
                    role='guru',
                    is_active=True,
                    created_at=waktu_sekarang,
                    updated_at=waktu_sekarang
                )

                GuruProfiles.objects.create(
                    user=user,
                    nip=nip
                )

            messages.success(
                request,
                'Guru berhasil ditambahkan!'
            )

            return redirect('data_guru')

        except Exception as e:

            messages.error(
                request,
                f'Gagal menambahkan guru: {str(e)}'
            )

    return render(
        request,
        'jurnal/dashboard/admin/tambah_guru.html'
    )


# ==========================================
# EDIT GURU ADMIN
# ==========================================
@never_cache
@role_required('admin')
def edit_guru(request, user_id):

    guru = get_object_or_404(
        Users,
        id=user_id,
        role='guru'
    )

    if request.method == 'POST':

        nama = request.POST.get('nama', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')

        if not nama or not email:

            messages.error(
                request,
                'Nama dan email wajib diisi.'
            )

            return render(
                request,
                'jurnal/dashboard/admin/edit_guru.html',
                {'guru': guru}
            )

        email_terpakai = (
            Users.objects
            .filter(email=email)
            .exclude(id=guru.id)
            .exists()
        )

        if email_terpakai:

            messages.error(
                request,
                'Email sudah digunakan akun lain.'
            )

            return render(
                request,
                'jurnal/dashboard/admin/edit_guru.html',
                {'guru': guru}
            )

        try:

            guru.nama = nama
            guru.email = email

            if password:

                if len(password) < 8:

                    messages.error(
                        request,
                        'Password baru minimal 8 karakter.'
                    )

                    return render(
                        request,
                        'jurnal/dashboard/admin/edit_guru.html',
                        {'guru': guru}
                    )

                guru.password = password

            guru.updated_at = timezone.now()
            guru.save()

            messages.success(
                request,
                'Data guru berhasil diperbarui!'
            )

            return redirect('data_guru')

        except Exception as e:

            messages.error(
                request,
                f'Gagal memperbarui data guru: {str(e)}'
            )

    return render(
        request,
        'jurnal/dashboard/admin/edit_guru.html',
        {'guru': guru}
    )


# ==========================================
# NONAKTIFKAN GURU ADMIN
# ==========================================
@never_cache
@role_required('admin')
def hapus_guru(request, user_id):

    if request.method != 'POST':
        return redirect('data_guru')

    guru = get_object_or_404(
        Users,
        id=user_id,
        role='guru'
    )

    if not guru.is_active:

        messages.warning(
            request,
            'Akun guru sudah dinonaktifkan.'
        )

        return redirect('data_guru')

    try:

        guru.is_active = False
        guru.updated_at = timezone.now()

        guru.save(
            update_fields=[
                'is_active',
                'updated_at'
            ]
        )

        messages.success(
            request,
            f'Akun guru {guru.nama} berhasil dinonaktifkan. '
            'Data jurnal dan laporan tetap tersimpan.'
        )

    except Exception as e:

        messages.error(
            request,
            f'Gagal menonaktifkan akun guru: {str(e)}'
        )

    return redirect('data_guru')


# ==========================================
# DATA SISWA ADMIN
# ==========================================
@never_cache
@role_required('admin')
def data_siswa(request):

    siswa = (
        Siswa.objects
        .select_related('kelas')
        .all()
        .order_by('id')
    )

    return render(
        request,
        'jurnal/dashboard/admin/data_siswa.html',
        {
            'nama': request.session.get('nama'),
            'siswa': siswa,
            'totalSiswa': siswa.count(),
        }
    )


# ==========================================
# TAMBAH SISWA ADMIN
# ==========================================
# ==========================================
# TAMBAH SISWA ADMIN + AKUN ORANG TUA
# ==========================================

# ==========================================
# TAMBAH SISWA ADMIN + AKUN ORANG TUA
# ==========================================
@never_cache
@role_required('admin')
def tambah_siswa(request):

    kelas = Kelas.objects.all().order_by('nama_kelas')
    errors = []
    form_data = {}

    if request.method == 'POST':

        nama = request.POST.get('nama', '').strip()
        nis = request.POST.get('nis', '').strip()
        nama_ortu = request.POST.get('nama_ortu', '').strip()
        email_ortu = request.POST.get('email_ortu', '').strip().lower()
        password_ortu = request.POST.get('password_ortu', '')
        kelas_id = request.POST.get('kelas_id', '').strip()

        form_data = {
            'nama': nama,
            'nis': nis,
            'nama_ortu': nama_ortu,
            'email_ortu': email_ortu,
            'kelas_id': kelas_id,
        }

        # VALIDASI DATA SISWA
        if not nama:
            errors.append('Nama siswa wajib diisi.')

        if not nis:
            errors.append('NIS wajib diisi.')
        elif Siswa.objects.filter(nis=nis).exists():
            errors.append('NIS sudah terdaftar.')

        if not nama_ortu:
            errors.append('Nama orang tua wajib diisi.')

        # VALIDASI AKUN ORANG TUA
        if not email_ortu:
            errors.append('Email orang tua wajib diisi.')
        elif Users.objects.filter(email=email_ortu).exists():
            errors.append('Email orang tua sudah terdaftar.')

        if not password_ortu:
            errors.append('Password orang tua wajib diisi.')
        elif len(password_ortu) < 8:
            errors.append('Password minimal 8 karakter.')

        # VALIDASI KELAS
        kelas_dipilih = None

        if not kelas_id:
            errors.append('Silakan pilih kelas.')
        else:
            try:
                kelas_dipilih = Kelas.objects.get(id=kelas_id)
            except (Kelas.DoesNotExist, ValueError):
                errors.append('Kelas tidak valid.')

        # SIMPAN DATA KE DUA TABEL
        if not errors:
            try:
                waktu_sekarang = timezone.now()

                with transaction.atomic():

                    # 1. BUAT AKUN ORANG TUA DI TABEL USERS
                    Users.objects.create(
                        nama=nama_ortu,
                        email=email_ortu,
password=password_ortu,                        role='orang_tua',
                        is_active=True,
                        created_at=waktu_sekarang,
                        updated_at=waktu_sekarang
                    )

                    # 2. SIMPAN SISWA DI TABEL SISWA
                    siswa = Siswa.objects.create(
                        nama=nama,
                        nis=nis,
                        nama_ortu=nama_ortu,
                        kelas=kelas_dipilih
                    )

                messages.success(
                    request,
                    f'Siswa {siswa.nama} dan akun orang tua berhasil dibuat!'
                )

                return redirect('data_siswa')

            except IntegrityError as e:
                print(f"INTEGRITY ERROR TAMBAH SISWA: {e}")
                errors.append(
                    f'Data gagal disimpan karena konflik database: {e}'
                )

            except Exception as e:
                print(f"ERROR TAMBAH SISWA: {type(e).__name__}: {e}")
                errors.append(
                    f'Gagal menyimpan data: {type(e).__name__}: {e}'
                )

    # TAMPILKAN FORM
    return render(
        request,
        'jurnal/dashboard/admin/tambah_siswa.html',
        {
            'nama': request.session.get('nama'),
            'kelas': kelas,
            'errors': errors,
            'form_data': form_data,
        }
    )

# ==========================================
# EDIT SISWA ADMIN
# ==========================================
@never_cache
@role_required('admin')
def edit_siswa(request, siswa_id):

    siswa = get_object_or_404(
        Siswa,
        id=siswa_id
    )

    kelas = Kelas.objects.all().order_by('nama_kelas')
    errors = []

    if request.method == 'POST':

        nama = request.POST.get('nama', '').strip()
        nis = request.POST.get('nis', '').strip()
        nama_ortu = request.POST.get('nama_ortu', '').strip()
        kelas_id = request.POST.get('kelas_id', '').strip()

        if not nama:
            errors.append('Nama lengkap siswa wajib diisi.')

        if not nis:
            errors.append('NIS wajib diisi.')

        elif Siswa.objects.filter(
            nis=nis
        ).exclude(
            id=siswa.id
        ).exists():

            errors.append('NIS sudah digunakan siswa lain.')

        if not nama_ortu:
            errors.append('Nama orang tua wajib diisi.')

        kelas_dipilih = None

        if not kelas_id:
            errors.append('Silakan pilih kelas.')

        else:

            try:
                kelas_dipilih = Kelas.objects.get(id=kelas_id)

            except (Kelas.DoesNotExist, ValueError):
                errors.append('Kelas yang dipilih tidak valid.')

        if not errors:

            try:

                siswa.nama = nama
                siswa.nis = nis
                siswa.nama_ortu = nama_ortu
                siswa.kelas = kelas_dipilih
                siswa.save()

                messages.success(
                    request,
                    f'Data siswa {nama} berhasil diperbarui.'
                )

                return redirect('data_siswa')

            except Exception as e:

                errors.append(
                    f'Gagal memperbarui data siswa: {str(e)}'
                )

    return render(
        request,
        'jurnal/dashboard/admin/edit_siswa.html',
        {
            'nama': request.session.get('nama'),
            'siswa': siswa,
            'kelas': kelas,
            'errors': errors,
            'form_data': request.POST if request.method == 'POST' else {},
        }
    )


# ==========================================
# HAPUS SISWA ADMIN
# ==========================================
@never_cache
@role_required('admin')
def hapus_siswa(request, siswa_id):

    if request.method != 'POST':
        return redirect('data_siswa')

    siswa = get_object_or_404(
        Siswa,
        id=siswa_id
    )

    nama_siswa = siswa.nama

    try:

        siswa.delete()

        messages.success(
            request,
            f'Data siswa {nama_siswa} berhasil dihapus.'
        )

    except Exception as e:

        messages.error(
            request,
            'Data siswa gagal dihapus. '
            'Kemungkinan siswa masih terhubung dengan data laporan '
            'atau data lainnya. '
            f'Detail: {str(e)}'
        )

    return redirect('data_siswa')


# ==========================================
# REKAP JURNAL GURU ADMIN
# ==========================================
@never_cache
@role_required('admin')
def admin_jurnal(request):

    guru = (
        GuruProfiles.objects
        .select_related('user')
        .filter(user__role='guru')
        .order_by('user__nama')
    )

    jurnal = (
        JurnalMengajar.objects
        .select_related(
            'guru__user',
            'mapel',
            'kelas'
        )
        .all()
        .order_by('-tanggal')
    )

    guru_id = request.GET.get('guru_id', '').strip()

    if guru_id:
        jurnal = jurnal.filter(guru_id=guru_id)

    tanggal_mulai = request.GET.get(
        'tanggal_mulai',
        ''
    ).strip()

    if tanggal_mulai:
        jurnal = jurnal.filter(tanggal__gte=tanggal_mulai)

    tanggal_selesai = request.GET.get(
        'tanggal_selesai',
        ''
    ).strip()

    if tanggal_selesai:
        jurnal = jurnal.filter(tanggal__lte=tanggal_selesai)

    data_jurnal = []

    for item in jurnal:

        data_jurnal.append({
            'nama_guru': (
                item.guru.user.nama
                if item.guru and item.guru.user
                else '-'
            ),

            'tanggal': item.tanggal,

            'nama_mapel': (
                item.mapel.nama_mapel
                if item.mapel
                else '-'
            ),

            'nama_kelas': (
                item.kelas.nama_kelas
                if item.kelas
                else '-'
            ),

            'topik': item.topik or '-',
            'kegiatan': item.kegiatan or '-',
            'jumlah_hadir': item.jumlah_hadir or 0,
            'catatan': item.catatan or '-',
        })

    context = {
        'nama': request.session.get('nama'),
        'guru': guru,
        'jurnal': data_jurnal,
        'guru_id': guru_id,
        'tanggal_mulai': tanggal_mulai,
        'tanggal_selesai': tanggal_selesai,
        'totalJurnal': len(data_jurnal),
    }

    return render(
        request,
        'jurnal/dashboard/admin/rekap_jurnal_guru.html',
        context
    )


# ==========================================
# LAPORAN ADMIN
# ==========================================
@never_cache
@role_required('admin')
def admin_laporan(request):

    data_orang_tua = (
        LaporanOrangTua.objects
        .select_related(
            'laporan',
            'laporan__siswa'
        )
        .all()
        .order_by('-tanggal_kirim')
    )

    laporan_orang_tua = []

    for item in data_orang_tua:

        laporan = item.laporan

        laporan_orang_tua.append({
            'id': item.id,

            'nama_siswa': (
                laporan.siswa.nama
                if laporan and laporan.siswa
                else '-'
            ),

            'nama_ortu': item.nama_ortu or '-',

            'periode': (
                laporan.periode
                if laporan else '-'
            ),

            'ringkasan': (
                laporan.ringkasan
                if laporan else '-'
            ),

            'tanggal_kirim': item.tanggal_kirim,
        })

    data_siswa = (
        LaporanSiswa.objects
        .select_related(
            'guru__user',
            'siswa'
        )
        .all()
        .order_by('-created_at')
    )

    laporan_siswa = []

    for item in data_siswa:

        laporan_siswa.append({
            'id': item.id,

            'nama_guru': (
                item.guru.user.nama
                if item.guru and item.guru.user
                else '-'
            ),

            'nama_siswa': (
                item.siswa.nama
                if item.siswa
                else '-'
            ),

            'periode': item.periode or '-',
            'ringkasan': item.ringkasan or '-',
            'status': item.status or '-',
            'created_at': item.created_at,
            'updated_at': item.updated_at,
        })

    return render(
        request,
        'jurnal/dashboard/admin/laporan.html',
        {
            'laporanOrangTua': laporan_orang_tua,
            'laporanSiswa': laporan_siswa,
            'nama': request.session.get('nama'),
        }
    )


# ==========================================
# HAPUS LAPORAN ORANG TUA ADMIN
# ==========================================
@never_cache
@role_required('admin')
def hapus_laporan_orang_tua(request, id):

    if request.method != 'POST':
        return redirect('admin_laporan')

    laporan = get_object_or_404(
        LaporanOrangTua,
        id=id
    )

    try:

        laporan.delete()

        messages.success(
            request,
            'Laporan orang tua berhasil dihapus.'
        )

    except Exception as e:

        messages.error(
            request,
            f'Laporan orang tua gagal dihapus: {str(e)}'
        )

    return redirect('admin_laporan')


# ==========================================
# HAPUS LAPORAN SISWA ADMIN
# ==========================================
@never_cache
@role_required('admin')
def hapus_laporan_siswa(request, id):

    if request.method != 'POST':
        return redirect('admin_laporan')

    laporan = get_object_or_404(
        LaporanSiswa,
        id=id
    )

    try:

        laporan.delete()

        messages.success(
            request,
            'Laporan siswa berhasil dihapus.'
        )

    except Exception as e:

        messages.error(
            request,
            f'Laporan siswa gagal dihapus: {str(e)}'
        )

    return redirect('admin_laporan')


# ==========================================
# ISI JURNAL MENGAJAR GURU
# ==========================================

@never_cache
@role_required('guru')
def isi_jurnal(request):

    guru = get_guru_login(request)

    if not guru:
        messages.error(
            request,
            'Profil guru tidak ditemukan.'
        )
        return redirect('dashboard_guru')

    mapel = MataPelajaran.objects.all().order_by('nama_mapel')
    kelas = Kelas.objects.all().order_by('nama_kelas')
    errors = []

    # Mengambil ringkasan dari Virtual IoT
    kegiatan_iot = request.session.pop('kegiatan_iot', '')

    if request.method == 'POST':

        tanggal = request.POST.get('tanggal', '').strip()
        mapel_id = request.POST.get('mapel_id', '').strip()
        kelas_id = request.POST.get('kelas_id', '').strip()
        topik = request.POST.get('topik', '').strip()
        kegiatan = request.POST.get('kegiatan', '').strip()
        jumlah_hadir = request.POST.get('jumlah_hadir', '').strip()
        catatan = request.POST.get('catatan', '').strip()

        if not tanggal:
            errors.append('Tanggal wajib diisi.')

        if not mapel_id:
            errors.append('Mata pelajaran wajib dipilih.')

        if not kelas_id:
            errors.append('Kelas wajib dipilih.')

        if not topik:
            errors.append('Topik pembelajaran wajib diisi.')

        if not jumlah_hadir:
            errors.append('Jumlah siswa hadir wajib diisi.')

        else:
            try:
                jumlah_hadir = int(jumlah_hadir)

                if jumlah_hadir < 0:
                    errors.append(
                        'Jumlah hadir tidak boleh negatif.'
                    )

            except ValueError:
                errors.append(
                    'Jumlah hadir harus berupa angka.'
                )

        mapel_dipilih = None
        kelas_dipilih = None
        tanggal_valid = parse_date(tanggal)

        if tanggal and not tanggal_valid:
            errors.append('Tanggal tidak valid.')

        if mapel_id:
            mapel_dipilih = MataPelajaran.objects.filter(
                id=mapel_id
            ).first()

            if not mapel_dipilih:
                errors.append('Mata pelajaran tidak valid.')

        if kelas_id:
            kelas_dipilih = Kelas.objects.filter(
                id=kelas_id
            ).first()

            if not kelas_dipilih:
                errors.append('Kelas tidak valid.')

        if not errors:
            try:
                JurnalMengajar.objects.create(
                    guru=guru,
                    mapel=mapel_dipilih,
                    kelas=kelas_dipilih,
                    tanggal=tanggal_valid,
                    topik=topik,
                    kegiatan=kegiatan,
                    jumlah_hadir=jumlah_hadir,
                    catatan=catatan,
                    created_at=timezone.now(),
                    updated_at=timezone.now()
                )

                messages.success(
                    request,
                    'Jurnal mengajar berhasil disimpan.'
                )

                return redirect('dashboard_guru')

            except Exception as e:
                errors.append(
                    f'Gagal menyimpan jurnal: {str(e)}'
                )

    return render(
        request,
        'jurnal/dashboard/guru/isi_jurnal.html',
        {
            'nama': request.session.get('nama'),
            'mapel': mapel,
            'kelas': kelas,
            'errors': errors,
            'kegiatan': (
                request.POST.get('kegiatan', '')
                if request.method == 'POST'
                else kegiatan_iot
            ),
            'form_data': (
                request.POST
                if request.method == 'POST'
                else {}
            ),
        }
    )



# ==========================================
# RIWAYAT JURNAL GURU
# ==========================================
@never_cache
@role_required('guru')
def riwayat_jurnal(request):

    guru = get_guru_login(request)

    if not guru:

        messages.error(
            request,
            'Data profil guru tidak ditemukan.'
        )

        return redirect('dashboard_guru')

    riwayatJurnal = (
        JurnalMengajar.objects
        .filter(guru_id=guru.id)
        .select_related('mapel', 'kelas')
        .order_by('-tanggal', '-id')
    )

    return render(
        request,
        'jurnal/dashboard/guru/riwayat_jurnal.html',
        {
            'nama': request.session.get('nama', 'Guru'),
            'riwayatJurnal': riwayatJurnal,
            'total_jurnal': riwayatJurnal.count(),

            'total_hadir': (
                riwayatJurnal.aggregate(
                    total=Sum('jumlah_hadir')
                )['total'] or 0
            ),

            'total_hari': (
                riwayatJurnal.values('tanggal')
                .distinct()
                .count()
            ),
        }
    )


# ==========================================
# DATA SISWA GURU
# ==========================================

# ==========================================
# DATA SISWA GURU - CLASS BASED VIEW
# ==========================================

@method_decorator(never_cache, name='dispatch')
@method_decorator(role_required('guru'), name='dispatch')
class DataSiswaGuruView(View):

    def get(self, request):

        siswa = (
            Siswa.objects
            .select_related('kelas')
            .all()
            .order_by('nama')
        )

        context = {
            'nama': request.session.get('nama', 'Guru'),
            'siswa': siswa,
            'totalSiswa': siswa.count(),
        }

        return render(
            request,
            'jurnal/dashboard/guru/data_siswa.html',
            context
        )


# ==========================================
# TAMBAH SISWA GURU
# ==========================================
@never_cache
@role_required('guru')
def tambah_siswa_guru(request):

    kelas = Kelas.objects.all().order_by('nama_kelas')

    if request.method == 'POST':

        nama = request.POST.get('nama', '').strip()
        nis = request.POST.get('nis', '').strip()
        nama_ortu = request.POST.get('nama_ortu', '').strip()
        kelas_id = request.POST.get('kelas', '').strip()

        if not nama or not nis or not nama_ortu or not kelas_id:

            messages.error(
                request,
                'Semua field wajib diisi.'
            )

        elif Siswa.objects.filter(nis=nis).exists():

            messages.error(
                request,
                'NIS sudah terdaftar.'
            )

        else:

            kelas_obj = get_object_or_404(
                Kelas,
                id=kelas_id
            )

            Siswa.objects.create(
                nama=nama,
                nis=nis,
                nama_ortu=nama_ortu,
                kelas=kelas_obj
            )

            messages.success(
                request,
                'Data siswa berhasil ditambahkan.'
            )

            return redirect('data_siswa_guru')

    return render(
        request,
        'jurnal/dashboard/guru/tambah_siswa.html',
        {
            'kelas': kelas,
            'nama': request.session.get('nama', 'Guru'),
        }
    )


# ==========================================
# EDIT SISWA GURU
# ==========================================
@never_cache
@role_required('guru')
def edit_siswa_guru(request, id):

    siswa = get_object_or_404(
        Siswa,
        id=id
    )

    kelas = Kelas.objects.all().order_by('nama_kelas')

    if request.method == 'POST':

        nama = request.POST.get('nama', '').strip()
        nis = request.POST.get('nis', '').strip()
        nama_ortu = request.POST.get('nama_ortu', '').strip()
        kelas_id = request.POST.get('kelas', '').strip()

        if not nama or not nis or not nama_ortu or not kelas_id:

            messages.error(
                request,
                'Semua field wajib diisi.'
            )

        elif Siswa.objects.filter(
            nis=nis
        ).exclude(
            id=id
        ).exists():

            messages.error(
                request,
                'NIS sudah digunakan siswa lain.'
            )

        else:

            kelas_obj = get_object_or_404(
                Kelas,
                id=kelas_id
            )

            siswa.nama = nama
            siswa.nis = nis
            siswa.nama_ortu = nama_ortu
            siswa.kelas = kelas_obj

            siswa.save()

            messages.success(
                request,
                'Data siswa berhasil diperbarui.'
            )

            return redirect('data_siswa_guru')

    return render(
        request,
        'jurnal/dashboard/guru/edit_siswa.html',
        {
            'siswa': siswa,
            'kelas': kelas,
            'nama': request.session.get('nama', 'Guru'),
        }
    )


# ==========================================
# HAPUS SISWA GURU
# ==========================================
@never_cache
@role_required('guru')
def hapus_siswa_guru(request, id):

    if request.method != 'POST':
        return redirect('data_siswa_guru')

    siswa = get_object_or_404(
        Siswa,
        id=id
    )

    if LaporanSiswa.objects.filter(
        siswa_id=siswa.id
    ).exists():

        messages.error(
            request,
            f'Siswa "{siswa.nama}" tidak dapat dihapus karena masih memiliki data laporan.'
        )

        return redirect('data_siswa_guru')

    try:

        nama_siswa = siswa.nama
        siswa.delete()

        messages.success(
            request,
            f'Data siswa {nama_siswa} berhasil dihapus.'
        )

    except Exception:

        messages.error(
            request,
            'Data siswa gagal dihapus karena masih digunakan oleh data lain.'
        )

    return redirect('data_siswa_guru')


# ==========================================
# DAFTAR LAPORAN SISWA GURU
# ==========================================
@never_cache
@role_required('guru')
def laporan_siswa_guru(request):

    guru = get_guru_login(request)

    if not guru:

        messages.error(
            request,
            'Profil guru tidak ditemukan.'
        )

        return redirect('dashboard_guru')

    laporan = (
        LaporanSiswa.objects
        .filter(guru_id=guru.id)
        .select_related('siswa')
        .order_by('-created_at', '-id')
    )

    return render(
        request,
        'jurnal/dashboard/guru/laporan_siswa.html',
        {
            'laporan': laporan,
            'nama': request.session.get('nama', 'Guru'),
        }
    )


# ==========================================
# TAMBAH LAPORAN SISWA GURU
# ==========================================
@never_cache
@role_required('guru')
def tambah_laporan_siswa_guru(request):

    guru = get_guru_login(request)

    if not guru:

        messages.error(
            request,
            'Profil guru tidak ditemukan.'
        )

        return redirect('dashboard_guru')

    daftar_siswa = (
        Siswa.objects
        .select_related('kelas')
        .all()
        .order_by('nama')
    )

    errors = []
    form_data = {}

    if request.method == 'POST':

        siswa_id = (
            request.POST.get('siswa_id')
            or request.POST.get('siswa')
            or ''
        ).strip()

        periode = request.POST.get('periode', '').strip()
        ringkasan = request.POST.get('ringkasan', '').strip()
        status = request.POST.get('status', '').strip()

        form_data = {
            'siswa_id': siswa_id,
            'periode': periode,
            'ringkasan': ringkasan,
            'status': status,
        }

        if not siswa_id:
            errors.append('Silakan pilih siswa.')

        if not periode:
            errors.append('Periode laporan wajib diisi.')

        if not ringkasan:
            errors.append('Ringkasan perkembangan wajib diisi.')

        if status not in ['Online', 'Offline']:
            errors.append('Status laporan tidak valid.')

        siswa_dipilih = None

        if siswa_id:

            try:
                siswa_dipilih = Siswa.objects.get(
                    id=int(siswa_id)
                )

            except (Siswa.DoesNotExist, ValueError, TypeError):
                errors.append('Data siswa tidak ditemukan.')

        if not errors:

            LaporanSiswa.objects.create(
                guru=guru,
                siswa=siswa_dipilih,
                periode=periode,
                ringkasan=ringkasan,
                status=status,
                created_at=timezone.now(),
                updated_at=timezone.now()
            )

            messages.success(
                request,
                'Laporan perkembangan siswa berhasil disimpan.'
            )

            return redirect('laporan_siswa_guru')

    return render(
        request,
        'jurnal/dashboard/guru/tambah_laporan_siswa.html',
        {
            'nama': request.session.get('nama', 'Guru'),
            'siswa': daftar_siswa,
            'form_data': form_data,
            'errors': errors,
        }
    )


# ==========================================
# EDIT LAPORAN SISWA GURU
# ==========================================

# ==========================================
# EDIT LAPORAN SISWA GURU
# ==========================================
@never_cache
@role_required('guru')
def edit_laporan_siswa_guru(request, id):

    guru = get_guru_login(request)

    if not guru:
        messages.error(
            request,
            'Profil guru tidak ditemukan.'
        )
        return redirect('dashboard_guru')

    laporan = get_object_or_404(
        LaporanSiswa,
        id=id,
        guru_id=guru.id
    )

    errors = []

    # Data awal laporan
    form_data = {
        'periode': laporan.periode,
        'ringkasan': laporan.ringkasan,
        'status': laporan.status,
    }

    if request.method == 'POST':

        periode = request.POST.get(
            'periode', ''
        ).strip()

        ringkasan = request.POST.get(
            'ringkasan', ''
        ).strip()

        status = request.POST.get(
            'status', ''
        ).strip()

        # Simpan input agar tidak hilang
        form_data = {
            'periode': periode,
            'ringkasan': ringkasan,
            'status': status,
        }

        # Validasi periode
        if not periode:
            errors.append(
                'Periode laporan wajib diisi.'
            )

        # Validasi ringkasan
        if not ringkasan:
            errors.append(
                'Ringkasan perkembangan wajib diisi.'
            )

        # Validasi status
        if status not in ['Online', 'Offline']:
            errors.append(
                'Status laporan tidak valid.'
            )

        # Update laporan
        if not errors:

            laporan.periode = periode
            laporan.ringkasan = ringkasan
            laporan.status = status
            laporan.updated_at = timezone.now()

            laporan.save()

            messages.success(
                request,
                'Laporan siswa berhasil diperbarui.'
            )

            return redirect('laporan_siswa_guru')

    return render(
        request,
        'jurnal/dashboard/guru/edit_laporan_siswa.html',
        {
            'nama': request.session.get('nama', 'Guru'),
            'laporan': laporan,
            'form_data': form_data,
            'errors': errors,
        }
    )



# ==========================================
# HAPUS LAPORAN SISWA GURU
# ==========================================
@never_cache
@role_required('guru')
def hapus_laporan_siswa_guru(request, id):

    if request.method != 'POST':
        return redirect('laporan_siswa_guru')

    guru = get_guru_login(request)

    if not guru:

        messages.error(
            request,
            'Profil guru tidak ditemukan.'
        )

        return redirect('dashboard_guru')

    laporan = get_object_or_404(
        LaporanSiswa,
        id=id,
        guru_id=guru.id
    )

    laporan.delete()

    messages.success(
        request,
        'Laporan perkembangan siswa berhasil dihapus.'
    )

    return redirect('laporan_siswa_guru')



# ==========================================
# EDIT JURNAL MENGAJAR GURU
# ==========================================
@never_cache
@role_required('guru')
def edit_jurnal(request, id):

    guru = get_guru_login(request)

    if not guru:
        messages.error(
            request,
            'Profil guru tidak ditemukan.'
        )
        return redirect('dashboard_guru')

    jurnal = get_object_or_404(
        JurnalMengajar,
        id=id,
        guru_id=guru.id
    )

    daftar_mapel = MataPelajaran.objects.all().order_by('nama_mapel')
    daftar_kelas = Kelas.objects.all().order_by('nama_kelas')

    errors = []

    # Data awal untuk mengisi form
    form_data = {
        'tanggal': jurnal.tanggal.strftime('%Y-%m-%d') if jurnal.tanggal else '',
        'mapel_id': str(jurnal.mapel_id or ''),
        'kelas_id': str(jurnal.kelas_id or ''),
        'topik': jurnal.topik or '',
        'kegiatan': jurnal.kegiatan or '',
        'jumlah_hadir': jurnal.jumlah_hadir if jurnal.jumlah_hadir is not None else '',
        'catatan': jurnal.catatan or '',
    }

    if request.method == 'POST':

        tanggal = request.POST.get('tanggal', '').strip()
        mapel_id = request.POST.get('mapel_id', '').strip()
        kelas_id = request.POST.get('kelas_id', '').strip()
        topik = request.POST.get('topik', '').strip()
        kegiatan = request.POST.get('kegiatan', '').strip()
        jumlah_hadir = request.POST.get('jumlah_hadir', '').strip()
        catatan = request.POST.get('catatan', '').strip()

        # Simpan input agar tidak hilang ketika validasi gagal
        form_data = {
            'tanggal': tanggal,
            'mapel_id': mapel_id,
            'kelas_id': kelas_id,
            'topik': topik,
            'kegiatan': kegiatan,
            'jumlah_hadir': jumlah_hadir,
            'catatan': catatan,
        }

        tanggal_valid = parse_date(tanggal)

        if not tanggal_valid:
            errors.append('Tanggal jurnal tidak valid.')

        mapel_dipilih = MataPelajaran.objects.filter(
            id=mapel_id
        ).first() if mapel_id else None

        if not mapel_dipilih:
            errors.append('Silakan pilih mata pelajaran yang valid.')

        kelas_dipilih = Kelas.objects.filter(
            id=kelas_id
        ).first() if kelas_id else None

        if not kelas_dipilih:
            errors.append('Silakan pilih kelas yang valid.')

        if not topik:
            errors.append('Topik pembelajaran wajib diisi.')

        if not kegiatan:
            errors.append('Kegiatan mengajar wajib diisi.')

        jumlah_hadir_valid = None

        try:
            jumlah_hadir_valid = int(jumlah_hadir)

            if jumlah_hadir_valid < 0:
                errors.append('Jumlah siswa hadir tidak boleh negatif.')

        except (ValueError, TypeError):
            errors.append('Jumlah siswa hadir harus berupa angka.')

        if not errors:

            jurnal.tanggal = tanggal_valid
            jurnal.mapel = mapel_dipilih
            jurnal.kelas = kelas_dipilih
            jurnal.topik = topik
            jurnal.kegiatan = kegiatan
            jurnal.jumlah_hadir = jumlah_hadir_valid
            jurnal.catatan = catatan
            jurnal.updated_at = timezone.now()

            jurnal.save()

            messages.success(
                request,
                'Jurnal mengajar berhasil diperbarui.'
            )

            return redirect('riwayat_jurnal')

    return render(
        request,
        'jurnal/dashboard/guru/edit_jurnal.html',
        {
            'nama': request.session.get('nama', 'Guru'),
            'jurnal': jurnal,
            'mapel': daftar_mapel,
            'kelas': daftar_kelas,
            'form_data': form_data,
            'errors': errors,
        }
    )


# ==========================================
# HAPUS JURNAL MENGAJAR GURU
# ==========================================
@never_cache
@role_required('guru')
def hapus_jurnal(request, id):

    if request.method != 'POST':
        return redirect('riwayat_jurnal')

    guru = get_guru_login(request)

    if not guru:
        messages.error(
            request,
            'Profil guru tidak ditemukan.'
        )
        return redirect('dashboard_guru')

    jurnal = get_object_or_404(
        JurnalMengajar,
        id=id,
        guru_id=guru.id
    )

    jurnal.delete()

    messages.success(
        request,
        'Jurnal mengajar berhasil dihapus.'
    )

    return redirect('riwayat_jurnal')



# ==========================================
# HAPUS JURNAL MENGAJAR GURU
# ==========================================
@never_cache
@role_required('guru')
def hapus_jurnal(request, id):

    if request.method != 'POST':
        return redirect('riwayat_jurnal')

    guru = get_guru_login(request)

    if not guru:

        messages.error(
            request,
            'Profil guru tidak ditemukan.'
        )

        return redirect('dashboard_guru')

    jurnal = get_object_or_404(
        JurnalMengajar,
        id=id,
        guru_id=guru.id
    )

    jurnal.delete()

    messages.success(
        request,
        'Jurnal mengajar berhasil dihapus.'
    )

    return redirect('riwayat_jurnal')

@never_cache
@role_required('guru')
def halaman_kirim_orangtua(request):
    guru = get_guru_login(request)

    if not guru:
        messages.error(request, 'Profil guru tidak ditemukan.')
        return redirect('dashboard_guru')

    laporan = LaporanSiswa.objects.filter(
        guru_id=guru.id,
        status__iexact='Online'
    ).select_related('siswa').order_by('-created_at')

    for item in laporan:
        item.sudah_dikirim = LaporanOrangTua.objects.filter(
            laporan_id=item.id
        ).exists()

    return render(
        request,
        'jurnal/dashboard/guru/kirim_orangtua.html',
        {
            'nama': request.session.get('nama', 'Guru'),
            'laporan': laporan,
        }
    )


@never_cache
@role_required('guru')
def kirim_laporan_orangtua(request, id):
    if request.method != 'POST':
        return redirect('halaman_kirim_orangtua')

    guru = get_guru_login(request)

    if not guru:
        messages.error(request, 'Profil guru tidak ditemukan.')
        return redirect('dashboard_guru')

    with transaction.atomic():
        laporan = get_object_or_404(
            LaporanSiswa.objects.select_for_update().select_related('siswa'),
            id=id,
            guru_id=guru.id,
            status__iexact='Online'
        )

        siswa = laporan.siswa

        if not siswa or not siswa.nama_ortu:
            messages.error(
                request,
                'Nama orang tua siswa belum tersedia.'
            )
            return redirect('halaman_kirim_orangtua')

        # Cek apakah laporan sudah pernah dikirim
        sudah_dikirim = LaporanOrangTua.objects.filter(
            laporan_id=laporan.id
        ).exists()

        if sudah_dikirim:
            messages.warning(
                request,
                'Laporan ini sudah pernah dikirim.'
            )
            return redirect('halaman_kirim_orangtua')

        # Simpan data ke tabel laporan_orang_tua
        LaporanOrangTua.objects.create(
            laporan_id=laporan.id,
            nama_ortu=siswa.nama_ortu,
            tanggal_kirim=timezone.localdate(),
            siswa_id=siswa.id
        )

        # Ubah status laporan dari Online menjadi Offline
        laporan.status = 'Offline'
        laporan.save(update_fields=['status'])

    messages.success(
        request,
        f'Laporan siswa {siswa.nama} berhasil dikirim dan status diubah menjadi Offline.'
    )

    return redirect('halaman_kirim_orangtua')


@never_cache
@role_required('orang_tua')
def laporan_orang_tua_pdf(request, id):
    nama_ortu = request.session.get('nama', 'Orang Tua')

    data_kirim = get_object_or_404(
        LaporanOrangTua.objects.select_related(
            'laporan',
            'laporan__siswa'
        ),
        laporan_id=id,
        nama_ortu=nama_ortu
    )

    laporan_siswa = data_kirim.laporan
    siswa = laporan_siswa.siswa

    data = {
        'nama_siswa': siswa.nama if siswa else '-',
        'nama_ortu': data_kirim.nama_ortu or '-',
        'periode': laporan_siswa.periode or '-',
        'tanggal_kirim': data_kirim.tanggal_kirim,
        'status': laporan_siswa.status or '-',
        'ringkasan': laporan_siswa.ringkasan or '-',
    }

    html = render_to_string(
        'jurnal/dashboard/orang_tua/laporan_pdf.html',
        {'laporan': data}
    )

    hasil_pdf = BytesIO()
    pdf = pisa.CreatePDF(html, dest=hasil_pdf)

    if pdf.err:
        return HttpResponse(
            'Gagal membuat PDF laporan.',
            status=500
        )

    response = HttpResponse(
        hasil_pdf.getvalue(),
        content_type='application/pdf'
    )

    response['Content-Disposition'] = (
        f'attachment; filename="laporan_siswa_{id}.pdf"'
    )

    return response

    
@never_cache
@role_required('orang_tua')
def laporan_orang_tua(request):
    nama_ortu = request.session.get('nama', 'Orang Tua')

    data_laporan = (
        LaporanOrangTua.objects
        .select_related('laporan', 'laporan__siswa')
        .filter(nama_ortu=nama_ortu)
        .order_by('-tanggal_kirim')
    )

    laporan = []

    for item in data_laporan:
        laporan_siswa = item.laporan

        if not laporan_siswa:
            continue

        siswa = laporan_siswa.siswa

        if not siswa:
            continue

        laporan.append({
            'id': laporan_siswa.id,
            'nama_siswa': siswa.nama,
            'nama_ortu': item.nama_ortu,
            'periode': laporan_siswa.periode,
            'ringkasan': laporan_siswa.ringkasan,
            'status': laporan_siswa.status,
            'tanggal_kirim': item.tanggal_kirim,
        })

    context = {
        'nama': nama_ortu,
        'laporan': laporan,
    }

    return render(
        request,
        'jurnal/dashboard/orang_tua/laporan_anak.html',
        context
    )

# ==========================================
# HAPUS AKTIVITAS SMART JOURNAL
# ==========================================

@require_POST
@role_required('guru')
def hapus_aktivitas_smart_journal(request, aktivitas_id):

    guru = get_guru_login(request)

    if not guru:
        messages.error(request, 'Akses guru tidak ditemukan.')
        return redirect('dashboard_guru')

    aktivitas = get_object_or_404(
        SmartJournalActivity,
        id=aktivitas_id,
        guru_id=guru.id
    )

    aktivitas.delete()

    messages.success(
        request,
        'Aktivitas Smart Journal berhasil dihapus.'
    )

    return redirect('dashboard_guru')


# ==========================================
# HAPUS SESI SMART JOURNAL
# ==========================================

@require_POST
@role_required('guru')
def hapus_sesi_smart_journal(request, sesi_id):

    guru = get_guru_login(request)

    if not guru:
        messages.error(request, 'Akses guru tidak ditemukan.')
        return redirect('dashboard_guru')

    sesi = get_object_or_404(
        SmartJournalSession,
        id=sesi_id,
        guru_id=guru.id
    )

    with transaction.atomic():

        # Hapus seluruh aktivitas yang terhubung dengan sesi
        SmartJournalActivity.objects.filter(
            sesi=sesi
        ).delete()

        # Hapus data sesi
        sesi.delete()

    messages.success(
        request,
        'Sesi Smart Journal beserta aktivitasnya berhasil dihapus.'
    )

    return redirect('dashboard_guru')


# ==========================================
# API LOGIN ANDROID JURNALKU GURU
# ==========================================

# ==========================================
# API LOGIN ANDROID JURNALKU GURU
# ==========================================


@csrf_exempt
@require_POST
def api_login(request):
    try:
        # Membaca data JSON dari Android
        data = json.loads(request.body)

        email = data.get('email', '').strip()
        password = data.get('password', '')

        # Validasi input
        if not email or not password:
            return JsonResponse({
                'success': False,
                'message': 'Email dan password wajib diisi.'
            }, status=400)

        # Mencari akun guru berdasarkan email
        user = Users.objects.filter(
            email=email,
            role='guru'
        ).first()

        if not user:
            return JsonResponse({
                'success': False,
                'message': 'Email atau password salah.'
            }, status=401)

        # Memeriksa password
        if user.password.startswith((
            'pbkdf2_sha256$',
            'argon2$',
            'bcrypt$',
            'bcrypt_sha256$'
        )):
            password_valid = check_password(
                password,
                user.password
            )
        else:
            password_valid = password == user.password

        if not password_valid:
            return JsonResponse({
                'success': False,
                'message': 'Email atau password salah.'
            }, status=401)

        # Memeriksa status akun
        if not user.is_active:
            return JsonResponse({
                'success': False,
                'message': 'Akun guru tidak aktif.'
            }, status=403)

        # LOGIN BERHASIL: SIMPAN SESSION GURU
        request.session['user_id'] = user.id
        request.session.save()

        return JsonResponse({
            'success': True,
            'message': 'Login berhasil.',
            'user': {
                'id': user.id,
                'nama': user.nama,
                'email': user.email,
                'role': user.role
            }
        }, status=200)

    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'message': 'Format data JSON tidak valid.'
        }, status=400)

    except Exception as e:
        print(
            f'ERROR API LOGIN: {type(e).__name__}: {e}'
        )

        return JsonResponse({
            'success': False,
            'message': 'Terjadi kesalahan pada server.'
        }, status=500)
