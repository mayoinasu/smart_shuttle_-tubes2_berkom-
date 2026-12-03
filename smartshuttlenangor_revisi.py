"SMART SHUTTLE ITB JATINANGOR"

#Program sederhana untuk membantu mahasiswa mengecek jadwal shuttle, merencanakan perjalanan
#ke kelas, membandingkan waktu shuttle dengan jalan kaki, dan berbagi informasi perjalanan melalui
#laporan komunitas.

#Catatan:
# Waktu tempuh dan jarak masih berupa perkiraan.

#mengambil alat bantu dari Python
try:
    from datetime import datetime, date   # datetime: jam sekarang, date: tanggal hari ini
    datetime_ada = True
except Exception:                         # modul tidak tersedia
    datetime_ada = False

# DATA UTAMA PROGRAM
# Daftar halte dibuat dengan mengikuti urutan yang dilewati shuttle.
halte = [
    "Gerbang Utama",          # indeks 0 -> titik berangkat
    "Labtek 1-B",             # indeks 1
    "GKU 2",                  # indeks 2
    "GKU 1",                  # indeks 3
    "Gedung Utama",           # indeks 4
    "Gedung KOICA",           # indeks 5
    "Gedung Serbaguna (GSG)"  # indeks 6
]

# Perkiraan waktu perjalanan (menit) dari satu halte ke halte berikutnya (acuan jalan kaki menggunakan google maps)
waktu_tempuh = [3, 1, 1, 2, 1, 2, 6]

# Jarak berjalan kaki (meter) antara dua halte yang bersebelahan.
jarak = [550, 230, 120, 190, 80, 150]  # data Google Maps (meter)

# Nama kendaraan yang akan digunakan. Urutannya akan bergantian dan berulang.
armada = ["Shuttle 1", "Shuttle 2", "Shuttle 3", "Buggy 1", "Buggy 2"]
jamMulai = "06:45"               # keberangkatan pertama dari Gerbang Utama
jamSelesai = "16:00"             # akhir jam operasional shuttle
jam_berangkat_terakhir = "15:45"  # keberangkatan terakhir (MASIH PERLU DIKONFIRMASI)
interval = 15                     # selang keberangkatan (menit) data dari g docs

# Asumsi yang digunakan dalam perhitungan program
kecepatanjalan = 80      # meter per menit (sekitar 4,8 km/jam)
waktu_siap_di_halte = 5   # penumpang disarankan sudah di halte 5 menit sebelum bus
batas_sering_telat = 5    # rata-rata telat lebih dari 5 menit = "sering telat"

# Pilihan keluhan yang bisa dipilih saat mengirim laporan perjalanan
daftarKeluhan = ["Telat", "Penuh", "Tidak nyaman", "Tidak ada"]

# Nama file untuk menyimpan laporan dari pengguna
namaFile = "laporan.txt"

# Untuk mencoba program dengan jam tertentu, isi misalnya "07:10".
# Kosongkan (None) agar program menggunakan jam dari komputer.
simulasi_jam = None

# tempat menyimpan data selama program jalan
# Kedua daftar ini akan diisi saat program dimulai.
jadwal = []    # daftar keberangkatan: [{"berangkat": menit, "armada": nama}, ...]
laporan = []   # semua laporan komunitas (satu laporan = satu dictionary)

# fungsi untuk mengubah waktu, supaya lebih mudah dihitung, jam diubah menjadi jumlah menit sejak
# tengah malam. Contohnya, 07:20 berarti (7 x 60) + 20 = 440 menit.

def ke_menit(teks):
    """Mengubah teks jam "07:20" menjadi angka menit (440).
    Jika formatnya salah, fungsi ini memunculkan ValueError."""
    teks = teks.strip().replace(".", ":")   # pengguna juga boleh menulis 07.20
    bagian = teks.split(":")                # "07:20" -> ["07", "20"]
    if len(bagian) != 2:                    # format harus terdiri dari jam dan menit
        raise ValueError("Format jam belum sesuai.")
    jam = int(bagian[0])                    # pastikan bagian jam diisi dengan angka
    menit = int(bagian[1])
    if jam < 0 or jam > 23 or menit < 0 or menit > 59:
        raise ValueError("Jam atau menit berada di luar rentang yang benar.")
    return jam * 60 + menit

def ke_jam(menit):
    #"Mengubah menit (440) menjadi teks jam "07:20"
    return f"{menit // 60:02d}:{menit % 60:02d}"

def bulatkan(angka):
    "Membulatkan angka desimal ke bilangan bulat terdekat (3,5 -> 4)."
    return int(angka + 0.5)

def jam_sekarang():
    "Mengembalikan jam sekarang dalam menit. Memakai simulasi_jam jika diisi, kalau tidak memakai jam laptop."""
    if simulasi_jam is not None:
        return ke_menit(simulasi_jam)
    if not datetime_ada:                  # modul datetime tidak ada -> tanya pengguna
        return minta_jam("Modul jam tidak tersedia. Ketik jam sekarang (HH:MM): ")
    sekarang = datetime.now()
    return sekarang.hour * 60 + sekarang.minute


def cek_operasional(sekarang):
    "Memeriksa apakah shuttle sedang beroperasi."
    "Mengembalikan True jika ya; jika tidak, mencetak pesan dan mengembalikan False."
    if ke_menit(awalhari) <= sekarang <= ke_menit(akhirhari):
        print("masuk")
        return True

# Fungsi untuk meminta input ke pengguna
def minta_angka(pertanyaan, terkecil, terbesar):
    "Meminta angka bulat antara terkecil dan terbesar, mengulangi sampai akhirnya benar."
    while True:
        isian = input(pertanyaan).strip()
        try:
            angka = int(isian)                       # mengubah isian menjadi angka
            if terkecil <= angka <= terbesar:        # memastikan angka yang diisi masih pada rentang yang diperbolehkan
                return angka
            print(f"Silahkan masukkan angka {terkecil} sampai {terbesar}.")
        except ValueError:                           # menampilkan pesan jika masukan bukan angka
            print("Masukan harus berupa angka. Coba lagi ya.")

def minta_jam(pertanyaan):
    "Menanyakan jam format HH:MM; ubah nilainya dalam menit."
    while True:
        isian = input(pertanyaan)
        try:
            return ke_menit(isian)
        except ValueError:
            print("Format jam belum sesuai. Gunakan contoh 07:20.")

def pilih_halte(pertanyaan):
    #Menampilkan daftar halte lalu meminta pengguna memilih satu. Boleh mengetik nomor (misal 4) atau nama (misal GKU 1).
    #Mengembalikan nama halte yang valid.
    print(pertanyaan)
    for i in range(len(halte)):                      # menampilkan semua halte dengan nomor pilihan
        print(f"  {i + 1}. {halte[i]}")
    while True:
        isian = input("Masukkan nomor atau nama halte: ").strip()
        if isian.isdigit():                          # memeriksa apakah pengguna memasukkan nomor
            nomor = int(isian)
            if 1 <= nomor <= len(halte):
                return halte[nomor - 1]              # indeks list dimulai dari 0
        else:
            for nama in halte:                       # mencocokan nama halte tanpa membedakan huruf besar dan kecil
                if nama.lower() == isian.lower():
                    return nama
        print("Nama halte belum ditemukan. Silakan coba lagi.")

# Melakukan pemeriksaan data dan menyusun jadwal
def muat_data():
    aman = True
    if len(waktu_tempuh) != len(halte):
        print("Data waktu tempuh belum sesuai dengan jumlah halte.")
        aman = False
    if len(jarak) != len(halte) - 1:
        print("Data jarak belum sesuai dengan jumlah ruas jalan.")
        aman = False
    if len(armada) == 0:
        print("Daftar kendaraan masih kosong.")
        aman = False
    if interval <= 0:
        print("Jarak waktu antar-keberangkatan harus lebih dari 0 menit.")
        aman = False
    if ke_menit(jamMulai) >= ke_menit(jamSelesai):
        print("Jam mulai operasional harus lebih awal daripada jam selesai.")
        aman = False
    if ke_menit(jam_berangkat_terakhir) < ke_menit(jamMulai):
        print("Jam keberangkatan terakhir tidak boleh lebih awal dari keberangkatan pertama.")
        aman = False
    return aman

def buat_jadwal():
    #Menyusun semua keberangkatan dari Gerbang Utama (06:45, 07:00, ... 15:45 = 37 bus).
    #Armada dipilih bergantian sesuai urutan armada.
    hasil = []
    berangkat = ke_menit(jamMulai)                   # mulai dari jadwal keberangkatan pertama
    terakhir = ke_menit(jam_berangkat_terakhir)
    nomor = 0                                         # penghitung bus ke-berapa
    while berangkat <= terakhir:                      # buat jadwal sampai waktu keberangkatan terakhir
        # gunakan sisa bagi agar urutan kendaraan terus berulang
        pilihan_armada = armada[nomor % len(armada)]
        hasil.append({"berangkat": berangkat, "armada": pilihan_armada})
        berangkat = berangkat + interval            # bus berikutnya 15 menit kemudian
        nomor = nomor + 1
    return hasil

# fungsi untuk menghitung perjalanan
def waktu_dari_gerbang(pilihan_halte):
    """Total menit dari Gerbang Utama sampai halte tertentu.
    Contoh: ke GKU 1 = 3 + 1 + 1 = 5 menit."""
    indeks = halte.index(pilihan_halte)
    total = 0
    for i in range(indeks):                           # jumlahkan waktu dari Gerbang Utama ke halte tujuan
        total = total + waktu_tempuh[i]
    return total


def waktu_perjalanan(asal, tujuan):
    #Lama perjalanan shuttle dari halte asal ke halte tujuan (menit).
    #Rute satu arah dan melingkar: kalau tujuan ada 'di belakang' asal, bus harus memutar 
    #lewat GSG dan Gerbang Utama dulu.
    i = halte.index(asal)
    indeks_tujuan = halte.index(tujuan)
    total = 0
    while i != indeks_tujuan:              # lanjutkan rute sampai tiba di halte tujuan
        total = total + waktu_tempuh[i]    # tambah waktu ke halte berikutnya
        i = (i + 1) % len(halte)           # setelah GSG, rute kembali lagi ke Gerbang Utama
    return total

def jarak_jalan_kaki(asal, tujuan):
    "Jarak jalan kaki (meter) antara dua halte, dijumlah dari segmen-segmen di antaranya."
    a = halte.index(asal)
    b = halte.index(tujuan)
    kecil = min(a, b)           # halte yang lebih awal di rute
    besar = max(a, b)
    total = 0
    for i in range(kecil, besar):
        total = total + jarak[i]
    return total

def jadwal_di_halte(halte):
    "Daftar jam bus tiba di sebuah halte."
    "JamTiba = jam berangkat dari Gerbang + waktu dari Gerbang ke halte itu."
    selisih = waktu_dari_gerbang(halte)
    hasil = []
    for bus in jadwal:
        hasil.append({
            "tiba": bus["berangkat"] + selisih,
            "berangkat": bus["berangkat"],
            "armada": bus["armada"]
        })
    return hasil


def cari_bus_berikutnya(halte, sekarang):
    "Mencari bus pertama yang jam tibanya >= jam sekarang. None jika sudah tidak ada."
    for bus in jadwal_di_halte(halte):     # periksa jadwal mulai dari keberangkatan paling awal
        if bus["tiba"] >= sekarang:
            return bus                     # jika ditemukan, gunakan bus tersebut
    return None

def rata_telat(halte, jam):
    #Rata-rata keterlambatan di halte pada jam tertentu, dari laporan komunitas.
    #Yang dihitung adalah laporan dalam 'jam yang sama' (07:20 -> semua laporan 07:00-07:59).
    #Mengembalikan (rata-rata, jumlah laporan). Jika belum ada laporan: (0, 0)."
    total = 0
    jumlah = 0
    for lap in laporan:
        if lap["halte"] == halte and lap["jadwal"] // 60 == jam // 60:
            total = total + lap["telat"]
            jumlah = jumlah + 1
    if jumlah == 0:
        return 0, 0
    return total / jumlah, jumlah

# membaca dan menyimpan laporan
# Format satu baris: tanggal,halte,jadwal,jam datang,telat,nilai,keluhan
# Contoh: 2026-11-26,GKU 1,07:20,07:27,7,3,Telat

def baca_laporan():
    "Membaca laporan.txt menjadi list. Jika file belum ada, mengembalikan list kosong."
    hasil = []
    try:
        with open(namaFile, "r", encoding="utf-8") as f:
            for baris in f:                           # baca laporan satu per satu
                baris = baris.strip()
                if baris == "":
                    continue                          # mengabaikan baris yang kosong
                bagian = baris.split(",")             # memisahkan setiap kolom berdasarkan tanda koma
                if len(bagian) != 7:
                    continue                          # mengabaikan baris yang formatnya tidak sesuai
                try:
                    lap = {
                        "tanggal": bagian[0],
                        "halte": bagian[1],
                        "jadwal": ke_menit(bagian[2]),
                        "datang": ke_menit(bagian[3]),
                        "telat": int(bagian[4]),
                        "nilai": int(bagian[5]),
                        "keluhan": bagian[6]
                    }
                except ValueError:
                    continue                          # mengabaikan laporan jika ada data yang tidak valid
                if lap["halte"] in halte:             # simpan hanya laporan dengan nama halte yang terdaftar
                    hasil.append(lap)
    except FileNotFoundError:
        pass                                          # jika belum ada file, program dimulai tanpa laporan sebelumnya
    except OSError:
        print("Catatan: file laporan.txt belum bisa dibaca. Program akan dimulai tanpa laporan sebelumnya.")
    return hasil

def simpan_laporan(lap):
    "Menambahkan satu laporan ke baris baru di laporan.txt."
    "Mengembalikan True jika berhasil."
    baris = ",".join([
        lap["tanggal"], lap["halte"],
        ke_jam(lap["jadwal"]), ke_jam(lap["datang"]),
        str(lap["telat"]), str(lap["nilai"]), lap["keluhan"]
    ])
    try:
        with open(namaFile, "a", encoding="utf-8") as f:   # mode a menambahkan data di akhir file dan membuat file jika belum tersedia
            f.write(baris + "\n")
        return True
    except OSError:
        print("Maaf, laporan belum berhasil disimpan. Silakan coba lagi nanti.")
        return False

# 6 fitur smart shuttle
def menu_bus_berikutnya():
    "fitur 1: menampilkan bus berikutnya di halte pilihan pengguna."
    sekarang = jam_sekarang()
    sekarang = jam_sekarang()
    if not cek_operasional(sekarang):
        return
    halte = pilih_halte("Di halte mana Anda menunggu?")
    bus = cari_bus_berikutnya(halte, sekarang)
    print(f"\nBus berikutnya di {halte} (sekarang {ke_jam(sekarang)}):")
    if bus is None:
        print("Sepertinya tidak ada jadwal shuttle lagi untuk hari ini.")
        return
    sisa = bus["tiba"] - sekarang                     # berapa menit lagi bus tiba
    print(f"Jadwal resmi: {ke_jam(bus['tiba'])} ({bus['armada']}), {sisa} menit lagi")
    rata, jumlah = rata_telat(halte, bus["tiba"])
    if jumlah > 0:                                    # ada laporan komunitas
        perkiraan = bus["tiba"] + bulatkan(rata)
        print(f"Menurut komunitas: sekitar {ke_jam(perkiraan)} "
              f"(rata-rata telat {bulatkan(rata)} menit, dari {jumlah} laporan)")
    else:
        print("Belum ada laporan pengguna untuk jam keberangkatan ini.")

def menu_jadwal_halte(pilihan):
    "fitur 2: menampilkan semua jadwal bus di satu halte hari ini."
    sekarang = jam_sekarang()
    if not cek_operasional(sekarang):
        return
    if pilihan != 0:
        halte = pilihan
    else:
        halte = pilih_halte("Jadwal halte mana yang ingin dilihat?")
    print(f"\nJadwal shuttle di {halte} (sekarang {ke_jam(sekarang)})")
    sudah_tandai = False                              # tandai hanya satu jadwal sebagai bus berikutnya
    for bus in jadwal_di_halte(halte):
        if bus["tiba"] < sekarang:
            keterangan = "sudah berangkat"
        elif not sudah_tandai:
            keterangan = "<- bus berikutnya"          # ini adalah jadwal terdekat yang belum terlewati
            sudah_tandai = True
        else:
            keterangan = ""
        print(f"{ke_jam(bus['tiba'])}  {bus['armada']:<10} {keterangan}")

def menu_rencana_kelas():
    "fitur 3: mencari bus terakhir yang masih sempat sampai sebelum kelas mulai."
    sekarang = jam_sekarang()
    if not cek_operasional(sekarang):
        return
    jam_kelas = minta_jam("Pukul berapa kelas dimulai? (HH:MM): ")

    if jam_kelas < sekarang: # Jika jadwal kelas yang dipilih sudah lewat, maka program tidak berjalan
            print("")
            print("Jadwal kelas sudah lewat")
            return
    
    print("Pilih gedung tujuan (bukan Gerbang Utama):")
    tujuan = pilih_halte("Gedung tujuan:")
    while tujuan == halte[0]:                         # Gerbang Utama adalah titik awal perjalanan, bukan gedung tujuan
        print("  Gerbang Utama merupakan titik keberangkatan. Silakan pilih gedung tujuan.")
        tujuan = pilih_halte("Gedung tujuan:")

    selisih = waktu_dari_gerbang(tujuan)              # lama perjalanan Gerbang -> tujuan
    ketemu = None
    # periksa jadwal dari yang paling akhir agar
    # bus yang ditemukan menjadi keberangkatan paling akhir yang masih memungkinkan.


    for bus in reversed(jadwal):
        if bus["berangkat"] < sekarang:
            continue                                  # lewati bus yang sudah berangkat
        tiba = bus["berangkat"] + selisih             # jam tiba menurut jadwal
        rata, jumlah = rata_telat(tujuan, tiba)
        tiba_nyata = tiba + bulatkan(rata)            # jam tiba + perkiraan telat komunitas
        if tiba_nyata <= jam_kelas:                   # sempat sebelum / tepat jam kelas
            ketemu = (bus, tiba, rata, jumlah)
            break                                     # berhenti, sudah ketemu

    print(f"\nKelas jam {ke_jam(jam_kelas)} di {tujuan}")
    if ketemu is None:
        print("Belum ada shuttle yang diperkirakan tiba sebelum kelas dimulai.")
        print("Anda bisa mempertimbangkan berjalan kaki atau berangkat lebih awal.")
        return
    bus, tiba, rata, jumlah = ketemu
    datang_gerbang = bus["berangkat"] - waktu_siap_di_halte   # disarankan tiba 5 menit sebelum shuttle berangkat
    print(f"Naik bus dari Gerbang Utama: {ke_jam(bus['berangkat'])} ({bus['armada']}), "
          f"tiba sekitar {ke_jam(tiba)}")
    print(f"Usahakan sudah tiba di Gerbang Utama paling lambat {ke_jam(datang_gerbang)}")
    if jumlah > 0:
        print(f"Catatan: jam segini biasanya telat {bulatkan(rata)} menit, jadi masih aman.")
    else:
        print("Catatan: belum ada laporan komunitas, hitungan memakai jadwal resmi.")
    if sekarang > datang_gerbang:                     # beri pengingat jika waktu keberangkatan sudah dekat
        print("Waktunya sudah cukup dekat. Segera menuju Gerbang Utama, ya!")

def menu_bandingkan():
    "fitur 4: membandingkan waktu naik shuttle dengan jalan kaki."
    sekarang = jam_sekarang()
    if not cek_operasional(sekarang):
        return
    asal = pilih_halte("Halte asal:")
    tujuan = pilih_halte("Halte tujuan:")
    if asal == tujuan:
        print("Halte asal dan tujuan sama. Anda sudah berada di tempat tujuan!")
        return

    # Menghitung waktu jalan kaki 
    jarak = jarak_jalan_kaki(asal, tujuan)
    jalanMenit = bulatkan(jarak / kecepatanjalan)   # hitung perkiraan waktu berdasarkan kecepatan berjalan kaki
    jarak_teks = f"{jarak:,}".replace(",", ".")       # tampilkan angka jarak dengan pemisah ribuan

    print(f"\n{asal} -> {tujuan} (sekarang {ke_jam(sekarang)})")

    # Menghitung waktu shuttle 
    bus = cari_bus_berikutnya(asal, sekarang)
    if bus is None:
        print("Shuttle: tidak ada jadwal keberangkatan lagi.")
        print(f"Jalan kaki: {jarak_teks} m = {jalanMenit} menit")
        print("Saran: berjalan kaki bisa menjadi pilihan.")
        return
    tunggu = bus["tiba"] - sekarang                   # hitung waktu tunggu sebelum shuttle tiba
    perjalanan = waktu_perjalanan(asal, tujuan)       # hitung lama perjalanan di dalam shuttle
    rata, jumlah = rata_telat(asal, bus["tiba"])
    telat = bulatkan(rata) if jumlah > 0 else 0       # gunakan data keterlambatan jika sudah ada laporan
    total = tunggu + perjalanan + telat               # total waktu mencakup waktu tunggu, perjalanan, dan perkiraan keterlambatan

    teks_telat = f" + telat {telat}" if telat > 0 else ""
    print(f"Shuttle   : tunggu {tunggu} + perjalanan {perjalanan}{teks_telat} = {total} menit")
    print(f"Jalan kaki: {jarak_teks} m = {jalanMenit} menit")

    # Membandingkan jalan kaki dengan shuttle
    if total < jalanMenit:
        print(f"Saran: naik shuttle karena lebih cepat {jalanMenit - total} menit.")
    elif total > jalanMenit:
        print(f"Saran: berjalan kaki karena lebih cepat {total - jalanMenit} menit.")
    else:
        print("Perkiraan waktunya sama. Silakan pilih cara perjalanan yang paling nyaman.")
        
def menu_lapor():
    "fitur 5: pengguna mengirim laporan setelah naik shuttle."
    print("\n=== LAPOR PERJALANAN ===")
    halte = pilih_halte("Di halte mana Anda naik?")
    menu_jadwal_halte(halte)
    print("")

    # Jadwal resmi harus format jam benar dan ada di jadwal halte tsb.
    jam_valid = []
    for bus in jadwal_di_halte(halte):
        jam_valid.append(bus["tiba"])
    while True:
        jadwal = minta_jam("Jam keberangkatan sesuai jadwal (HH:MM): ")
        if jadwal in jam_valid:
            break
        print(f"Jam tersebut belum tercantum dalam jadwal {halte}. Lihat fitur 2 untuk jadwal lengkap.")

    datang = minta_jam("Jam shuttle benar-benar tiba (HH:MM): ")
    nilai = minta_angka("Bagaimana penilaian Anda terhadap layanan shuttle? (1-5): ", 1, 5)

    print("Keluhan:")
    for i in range(len(daftarKeluhan)):
        print(f"  {i + 1}. {daftarKeluhan[i]}")
    pilihan = minta_angka("Pilih keluhan yang paling sesuai (1-4): ", 1, len(daftarKeluhan))
    keluhan = daftarKeluhan[pilihan - 1]
    telat = datang - jadwal                           # selisih antara waktu kedatangan dan jadwal resmi
    if telat < 0:
        telat = 0                                     # jika datang lebih awal, keterlambatan dihitung nol

    if datetime_ada:
        tanggal = date.today().isoformat()            # contoh format tanggal: 2026-11-26
    else:
        tanggal = "-"                                 # tanggal tidak diketahui
    laporan_baru = {
    "tanggal": tanggal,
    "halte": halte,
    "jadwal": jadwal,
    "datang": datang,
    "telat": telat,
    "nilai": nilai,
    "keluhan": keluhan
    }
    laporan.append(laporan_baru)                      # masukkan laporan ke daftar sementara
    simpan_laporan(laporan_baru)                      # simpan juga agar laporan tetap tersedia saat program dibuka kembali
    print(f"\nTerima kasih sudah berbagi pengalaman! Laporan tersimpan: {halte}, bus {ke_jam(jadwal)} telat {telat} menit.")


def menu_jadwal_komunitas():
    "fitur 6: rangkuman laporan komunitas per halte (jam berapa biasanya telat)."
    halte = pilih_halte("Rangkuman komunitas halte mana?")
    print(f"\n=== jadwal komunitas: {halte} ===")

    # Kumpulkan laporan halte ini saja
    laporan_halte = []
    for lap in laporan:
        if lap["halte"] == halte:
            laporan_halte.append(lap)
    if len(laporan_halte) == 0:
        print("Belum ada laporan pengguna untuk halte ini.")
        return

    # Mengelompokkan keterlambatan per jam. Kuncinya jam (7 = 07:00-08:00),
    # Jadi isinya daftar keterlambatan pada jam itu.
    per_jam = {}
    for lap in laporan_halte:
        jam = lap["jadwal"] // 60
        if jam not in per_jam:
            per_jam[jam] = []
        per_jam[jam].append(lap["telat"])

    print(f"{'Jam':<13}{'Rata-rata keterlambatan':<17}Laporan")
    for jam in sorted(per_jam):                       # tampilkan kelompok waktu dari pagi ke sore
        daftar = per_jam[jam]
        rata = sum(daftar) / len(daftar)
        rentang = f"{ke_jam(jam * 60)}-{ke_jam((jam + 1) * 60)}"
        teks = f"{rentang:<13}{'+' + str(bulatkan(rata)) + ' menit':<17}{len(daftar)}"
        if rata > batas_sering_telat:                 # keterlambatan di atas 5 menit ditandai sebagai sering terlambat
            teks = teks + " (!) sering telat"
        print(teks)

    # Rata-rata nilai layanan
    total_nilai = 0
    for lap in laporan_halte:
        total_nilai = total_nilai + lap["nilai"]
    rata_nilai = total_nilai / len(laporan_halte)
    print(f"\nRata-rata penilaian layanan: {rata_nilai:.1f}".replace(".", ",") + " / 5")

    # Keluhan yang paling sering muncul
    hitung = {}
    for lap in laporan_halte:
        hitung[lap["keluhan"]] = hitung.get(lap["keluhan"], 0) + 1   # hitung berapa kali setiap keluhan muncul
    terbanyak = None
    for nama in hitung:
        if terbanyak is None or hitung[nama] > hitung[terbanyak]:
            terbanyak = nama
    print(f"Keluhan yang paling sering dilaporkan: {terbanyak} ({hitung[terbanyak]} laporan)")

# jalankan program 
def tampilkan_menu():
    "Mencetak menu utama."
    print("\n=== SMART SHUTTLE ITB JATINANGOR ===")
    print("1. Bus berikutnya")
    print("2. Jadwal lengkap halte")
    print("3. Rencana ke kelas")
    print("4. Shuttle vs jalan kaki")
    print("5. Lapor perjalanan")
    print("6. Jadwal komunitas")
    print("0. Keluar")

def main():
    "Alur program: cek data -> susun jadwal -> baca laporan -> menu berulang."
    # Memastikan semua data utama sudah sesuai.
    if not muat_data():
        print("Program dihentikan karena data tidak valid.")
        return

    # Membuat seluruh jadwal keberangkatan.
    jadwal.extend(buat_jadwal())

    # Membaca laporan sebelumnya, jika file sudah tersedia.
    laporan.extend(baca_laporan())
    print(f"Jadwal berhasil disiapkan: {len(jadwal)} keberangkatan. laporan berhasil dimuat: {len(laporan)}.")

    # Menampilkan menu sampai pengguna memilih untuk keluar.
    while True:
        tampilkan_menu()
        pilihan = input("Mau menggunakan fitur yang mana? (0-6): ").strip()
        if pilihan == "1":
            menu_bus_berikutnya()
        elif pilihan == "2":
            menu_jadwal_halte(0)
        elif pilihan == "3":
            menu_rencana_kelas()
        elif pilihan == "4":
            menu_bandingkan()
        elif pilihan == "5":
            menu_lapor()
        elif pilihan == "6":
            menu_jadwal_komunitas()
        elif pilihan == "0":
            print("Terima kasih sudah menggunakan Smart Shuttle ITB Jatinangor. Semoga perjalanan Anda lancar!")
            break                                     # keluar dari loop -> program selesai
        else:
            print("Pilihan belum sesuai. Silakan masukkan angka 0 sampai 6.")

# Fungsi main() dijalankan saat file ini dibuka secara langsung.
main()