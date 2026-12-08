"""
=====================================================================
 APLIKASI SIMULASI TABUNGAN PENDIDIKAN ANAK
 Mata Kuliah : Dasar Pemrograman
 Bahasa      : Python 3 + Tkinter (GUI)
=====================================================================
 Aplikasi ini menghitung:
 1. Perkiraan biaya pendidikan anak di masa depan (karena inflasi).
 2. Perkiraan saldo tabungan orang tua saat anak masuk sekolah.
 3. Apakah tabungan CUKUP atau KURANG, dan berapa setoran bulanan
    yang dibutuhkan agar tabungan cukup.
=====================================================================
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog

# ---------------------------------------------------------------
# DATA AWAL (bisa diubah sesuai kebutuhan)
# Usia masuk tiap jenjang dan contoh biaya masuk saat ini (Rupiah).
# Biaya hanya contoh/asumsi, pengguna boleh mengganti di form.
# ---------------------------------------------------------------
JENJANG = {
    "SD": {"usia_masuk": 7, "biaya": 15_000_000},
    "SMP": {"usia_masuk": 13, "biaya": 20_000_000},
    "SMA": {"usia_masuk": 16, "biaya": 25_000_000},
    "Kuliah (S1)": {"usia_masuk": 18, "biaya": 60_000_000},
}

INFLASI_DEFAULT = 10.0   # persen per tahun (inflasi biaya pendidikan)
BUNGA_DEFAULT = 3.0      # persen per tahun (bunga/imbal hasil tabungan)


# ===============================================================
# BAGIAN 1: FUNGSI PERHITUNGAN (tanpa tampilan)
# ===============================================================

def format_rupiah(angka):
    """Mengubah angka menjadi teks Rupiah, contoh: 1500000 -> 'Rp 1.500.000'."""
    teks = f"{round(angka):,}".replace(",", ".")
    return "Rp " + teks


def baca_uang(teks):
    """Membaca input uang. Boleh ditulis '1.500.000', '1500000' atau 'Rp 1.500.000'."""
    bersih = teks.upper().replace("RP", "").replace(".", "").replace(",", "").strip()
    if bersih == "":
        raise ValueError("kosong")
    nilai = float(bersih)
    if nilai < 0:
        raise ValueError("negatif")
    return nilai


def baca_persen(teks):
    """Membaca input persen. Boleh memakai koma, contoh: '3,5' atau '3.5'."""
    bersih = teks.replace("%", "").replace(",", ".").strip()
    if bersih == "":
        raise ValueError("kosong")
    nilai = float(bersih)
    if nilai < 0:
        raise ValueError("negatif")
    return nilai


def biaya_masa_depan(biaya_sekarang, inflasi_persen, tahun):
    """Rumus nilai masa depan biaya: FV = PV x (1 + i)^n."""
    return biaya_sekarang * (1 + inflasi_persen / 100) ** tahun


def simulasi_tabungan(tabungan_awal, setoran_bulanan, bunga_persen, tahun, biaya_sekarang, inflasi_persen):
    """
    Mensimulasikan tabungan bulan demi bulan.
    Setiap bulan: saldo mendapat bunga, lalu ditambah setoran.
    Mengembalikan list berisi ringkasan setiap akhir tahun.
    """
    bunga_bulanan = bunga_persen / 100 / 12
    saldo = tabungan_awal
    total_setoran = tabungan_awal
    hasil_per_tahun = []

    for th in range(1, tahun + 1):          # perulangan per tahun
        for _ in range(12):                  # perulangan per bulan
            saldo = saldo * (1 + bunga_bulanan) + setoran_bulanan
            total_setoran += setoran_bulanan
        hasil_per_tahun.append({
            "tahun": th,
            "total_setoran": total_setoran,
            "saldo": saldo,
            "bunga": saldo - total_setoran,
            "biaya": biaya_masa_depan(biaya_sekarang, inflasi_persen, th),
        })
    return hasil_per_tahun


def setoran_dibutuhkan(target, tabungan_awal, bunga_persen, tahun):
    """
    Menghitung setoran bulanan minimal agar saldo akhir = target.
    Rumus anuitas: PMT = (Target - Awal x (1+r)^N) x r / ((1+r)^N - 1)
    """
    n_bulan = tahun * 12
    r = bunga_persen / 100 / 12
    if r == 0:
        kekurangan = target - tabungan_awal
        pmt = kekurangan / n_bulan
    else:
        nilai_awal_nanti = tabungan_awal * (1 + r) ** n_bulan
        pmt = (target - nilai_awal_nanti) * r / ((1 + r) ** n_bulan - 1)
    return max(pmt, 0)   # tidak mungkin setoran negatif


def hitung(data):
    """
    Fungsi utama perhitungan. Menerima dictionary input,
    mengembalikan dictionary hasil.
    """
    lama = data["usia_masuk"] - data["usia_anak"]
    if lama <= 0:
        raise ValueError(
            f"Usia anak ({data['usia_anak']} th) sudah mencapai/melewati usia masuk "
            f"{data['jenjang']} ({data['usia_masuk']} th)."
        )

    tabel = simulasi_tabungan(
        data["tabungan_awal"], data["setoran"], data["bunga"],
        lama, data["biaya_sekarang"], data["inflasi"],
    )
    target = biaya_masa_depan(data["biaya_sekarang"], data["inflasi"], lama)
    saldo_akhir = tabel[-1]["saldo"]
    selisih = saldo_akhir - target

    return {
        "lama": lama,
        "tabel": tabel,
        "target": target,
        "saldo_akhir": saldo_akhir,
        "selisih": selisih,
        "cukup": selisih >= 0,
        "setoran_ideal": setoran_dibutuhkan(target, data["tabungan_awal"], data["bunga"], lama),
        "persen_tercapai": saldo_akhir / target * 100 if target > 0 else 100,
    }


# ===============================================================
# BAGIAN 2: TAMPILAN (GUI) DENGAN TKINTER
# ===============================================================

class AplikasiTabungan:
    WARNA_UTAMA = "#1E6091"
    WARNA_LATAR = "#F4F7FA"
    WARNA_HIJAU = "#2D8A4E"
    WARNA_MERAH = "#C0392B"

    def __init__(self, root):
        self.root = root
        self.root.title("Simulasi Tabungan Pendidikan Anak")
        self.root.geometry("1060x700")
        self.root.minsize(960, 640)
        self.root.configure(bg=self.WARNA_LATAR)
        self.hasil_terakhir = None
        self.data_terakhir = None

        self.atur_gaya()
        self.buat_judul()

        badan = tk.Frame(root, bg=self.WARNA_LATAR)
        badan.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        self.buat_form(badan)
        self.buat_area_hasil(badan)

        self.isi_biaya_default()

    # ---------- pengaturan gaya ----------
    def atur_gaya(self):
        gaya = ttk.Style()
        try:
            gaya.theme_use("clam")
        except tk.TclError:
            pass
        gaya.configure("TLabelframe", background=self.WARNA_LATAR)
        gaya.configure("TLabelframe.Label", background=self.WARNA_LATAR,
                       foreground=self.WARNA_UTAMA, font=("Segoe UI", 10, "bold"))
        gaya.configure("TLabel", background=self.WARNA_LATAR, font=("Segoe UI", 10))
        gaya.configure("Treeview", rowheight=24, font=("Segoe UI", 9))
        gaya.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
        gaya.configure("Utama.TButton", font=("Segoe UI", 10, "bold"))

    # ---------- judul ----------
    def buat_judul(self):
        kepala = tk.Frame(self.root, bg=self.WARNA_UTAMA)
        kepala.pack(fill="x")
        tk.Label(kepala, text="Simulasi Tabungan Pendidikan Anak",
                 font=("Segoe UI", 17, "bold"), fg="white",
                 bg=self.WARNA_UTAMA).pack(anchor="w", padx=16, pady=(10, 0))
        tk.Label(kepala, text="Rencanakan dana sekolah anak dengan memperhitungkan inflasi dan bunga tabungan",
                 font=("Segoe UI", 10), fg="#D6E6F2",
                 bg=self.WARNA_UTAMA).pack(anchor="w", padx=16, pady=(0, 10))
        tk.Frame(self.root, height=12, bg=self.WARNA_LATAR).pack(fill="x")

    # ---------- form input ----------
    def buat_form(self, induk):
        form = ttk.LabelFrame(induk, text=" Data Input ", padding=12)
        form.pack(side="left", fill="y", padx=(0, 12))

        self.var_nama = tk.StringVar()
        self.var_usia = tk.StringVar(value="2")
        self.var_jenjang = tk.StringVar(value="Kuliah (S1)")
        self.var_biaya = tk.StringVar()
        self.var_inflasi = tk.StringVar(value=str(INFLASI_DEFAULT))
        self.var_awal = tk.StringVar(value="5.000.000")
        self.var_setoran = tk.StringVar(value="500.000")
        self.var_bunga = tk.StringVar(value=str(BUNGA_DEFAULT))

        baris = [
            ("Nama anak", self.var_nama, None),
            ("Usia anak sekarang (tahun)", self.var_usia, None),
            ("Target jenjang pendidikan", self.var_jenjang, "combo"),
            ("Biaya masuk saat ini (Rp)", self.var_biaya, None),
            ("Inflasi pendidikan (% / tahun)", self.var_inflasi, None),
            ("Tabungan awal (Rp)", self.var_awal, None),
            ("Setoran per bulan (Rp)", self.var_setoran, None),
            ("Bunga tabungan (% / tahun)", self.var_bunga, None),
        ]

        for i, (label, var, jenis) in enumerate(baris):
            ttk.Label(form, text=label).grid(row=i * 2, column=0, sticky="w", pady=(6 if i else 0, 2))
            if jenis == "combo":
                kotak = ttk.Combobox(form, textvariable=var, values=list(JENJANG.keys()),
                                     state="readonly", width=28)
                kotak.bind("<<ComboboxSelected>>", lambda e: self.isi_biaya_default())
            else:
                kotak = ttk.Entry(form, textvariable=var, width=31)
            kotak.grid(row=i * 2 + 1, column=0, sticky="we")

        self.label_usia_masuk = ttk.Label(form, text="", foreground="#555")
        self.label_usia_masuk.grid(row=16, column=0, sticky="w", pady=(8, 0))

        tombol = tk.Frame(form, bg=self.WARNA_LATAR)
        tombol.grid(row=17, column=0, sticky="we", pady=(14, 0))
        ttk.Button(tombol, text="Hitung Simulasi", style="Utama.TButton",
                   command=self.proses_hitung).pack(fill="x", ipady=4)
        ttk.Button(tombol, text="Reset", command=self.reset).pack(fill="x", pady=(6, 0))
        ttk.Button(tombol, text="Simpan Hasil (.txt)", command=self.simpan).pack(fill="x", pady=(6, 0))

        self.root.bind("<Return>", lambda e: self.proses_hitung())

    # ---------- area hasil ----------
    def buat_area_hasil(self, induk):
        kanan = tk.Frame(induk, bg=self.WARNA_LATAR)
        kanan.pack(side="left", fill="both", expand=True)

        # Ringkasan
        ringkas = ttk.LabelFrame(kanan, text=" Ringkasan Hasil ", padding=10)
        ringkas.pack(fill="x")
        self.label_status = tk.Label(ringkas, text="Isi data lalu tekan 'Hitung Simulasi'",
                                     font=("Segoe UI", 13, "bold"), bg=self.WARNA_LATAR,
                                     fg="#555", anchor="w")
        self.label_status.pack(fill="x")
        self.label_ringkasan = tk.Label(ringkas, text="", font=("Segoe UI", 10),
                                        bg=self.WARNA_LATAR, justify="left", anchor="w")
        self.label_ringkasan.pack(fill="x", pady=(4, 0))

        # Tab: grafik dan tabel
        tab = ttk.Notebook(kanan)
        tab.pack(fill="both", expand=True, pady=(10, 0))

        bingkai_grafik = tk.Frame(tab, bg="white")
        self.kanvas = tk.Canvas(bingkai_grafik, bg="white", highlightthickness=0)
        self.kanvas.pack(fill="both", expand=True)
        self.kanvas.bind("<Configure>", lambda e: self.gambar_grafik())
        tab.add(bingkai_grafik, text="  Grafik  ")

        bingkai_tabel = tk.Frame(tab)
        kolom = ("tahun", "usia", "setoran", "bunga", "saldo", "biaya")
        judul = ("Tahun ke-", "Usia Anak", "Total Setoran", "Bunga Didapat",
                 "Saldo Tabungan", "Perkiraan Biaya")
        self.tabel = ttk.Treeview(bingkai_tabel, columns=kolom, show="headings")
        for k, j in zip(kolom, judul):
            self.tabel.heading(k, text=j)
            self.tabel.column(k, anchor="center" if k in ("tahun", "usia") else "e",
                              width=80 if k in ("tahun", "usia") else 130)
        gulir = ttk.Scrollbar(bingkai_tabel, orient="vertical", command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=gulir.set)
        self.tabel.pack(side="left", fill="both", expand=True)
        gulir.pack(side="right", fill="y")
        tab.add(bingkai_tabel, text="  Tabel per Tahun  ")

    # ---------- logika tombol ----------
    def isi_biaya_default(self):
        info = JENJANG[self.var_jenjang.get()]
        self.var_biaya.set(format_rupiah(info["biaya"]).replace("Rp ", ""))
        self.label_usia_masuk.config(text=f"Usia masuk {self.var_jenjang.get()}: {info['usia_masuk']} tahun")

    def ambil_input(self):
        """Membaca dan memvalidasi semua input. Mengembalikan dictionary data."""
        nama = self.var_nama.get().strip() or "Anak"
        try:
            usia = int(self.var_usia.get().strip())
            if usia < 0 or usia > 25:
                raise ValueError
        except ValueError:
            raise ValueError("Usia anak harus bilangan bulat antara 0 sampai 25.")

        aturan = [
            ("Biaya masuk", self.var_biaya, baca_uang),
            ("Inflasi pendidikan", self.var_inflasi, baca_persen),
            ("Tabungan awal", self.var_awal, baca_uang),
            ("Setoran per bulan", self.var_setoran, baca_uang),
            ("Bunga tabungan", self.var_bunga, baca_persen),
        ]
        nilai = {}
        for nama_kolom, var, pembaca in aturan:
            try:
                nilai[nama_kolom] = pembaca(var.get())
            except ValueError:
                raise ValueError(f"'{nama_kolom}' harus berupa angka dan tidak boleh negatif.")

        if nilai["Biaya masuk"] == 0:
            raise ValueError("Biaya masuk tidak boleh 0.")
        if nilai["Inflasi pendidikan"] > 50 or nilai["Bunga tabungan"] > 50:
            raise ValueError("Persentase inflasi/bunga terlalu besar (maksimal 50%).")

        jenjang = self.var_jenjang.get()
        return {
            "nama": nama,
            "usia_anak": usia,
            "jenjang": jenjang,
            "usia_masuk": JENJANG[jenjang]["usia_masuk"],
            "biaya_sekarang": nilai["Biaya masuk"],
            "inflasi": nilai["Inflasi pendidikan"],
            "tabungan_awal": nilai["Tabungan awal"],
            "setoran": nilai["Setoran per bulan"],
            "bunga": nilai["Bunga tabungan"],
        }

    def proses_hitung(self):
        try:
            data = self.ambil_input()
            hasil = hitung(data)
        except ValueError as galat:
            messagebox.showerror("Input tidak valid", str(galat))
            return
        self.data_terakhir, self.hasil_terakhir = data, hasil
        self.tampilkan_ringkasan()
        self.isi_tabel()
        self.gambar_grafik()

    def tampilkan_ringkasan(self):
        d, h = self.data_terakhir, self.hasil_terakhir
        if h["cukup"]:
            self.label_status.config(
                text=f"CUKUP  -  Tabungan {d['nama']} lebih {format_rupiah(h['selisih'])}",
                fg=self.WARNA_HIJAU)
        else:
            self.label_status.config(
                text=f"KURANG  -  Tabungan {d['nama']} kurang {format_rupiah(-h['selisih'])}",
                fg=self.WARNA_MERAH)

        teks = (
            f"Lama menabung            : {h['lama']} tahun (sampai usia {d['usia_masuk']} th, masuk {d['jenjang']})\n"
            f"Perkiraan biaya nanti    : {format_rupiah(h['target'])}  (sekarang {format_rupiah(d['biaya_sekarang'])})\n"
            f"Perkiraan saldo tabungan : {format_rupiah(h['saldo_akhir'])}  ({h['persen_tercapai']:.1f}% dari target)\n"
            f"Setoran ideal per bulan  : {format_rupiah(h['setoran_ideal'])}  (setoran Anda {format_rupiah(d['setoran'])})"
        )
        self.label_ringkasan.config(text=teks, font="TkFixedFont")

    def isi_tabel(self):
        self.tabel.delete(*self.tabel.get_children())
        usia_awal = self.data_terakhir["usia_anak"]
        for baris in self.hasil_terakhir["tabel"]:
            self.tabel.insert("", "end", values=(
                baris["tahun"],
                f"{usia_awal + baris['tahun']} th",
                format_rupiah(baris["total_setoran"]),
                format_rupiah(baris["bunga"]),
                format_rupiah(baris["saldo"]),
                format_rupiah(baris["biaya"]),
            ))

    def gambar_grafik(self):
        """Menggambar grafik batang saldo tabungan vs garis biaya pendidikan."""
        k = self.kanvas
        k.delete("all")
        lebar, tinggi = k.winfo_width(), k.winfo_height()
        if self.hasil_terakhir is None or lebar < 50:
            k.create_text(lebar / 2, tinggi / 2, text="Grafik akan muncul setelah perhitungan",
                          fill="#999", font=("Segoe UI", 11))
            return

        tabel = self.hasil_terakhir["tabel"]
        kiri, kanan, atas, bawah = 90, 20, 40, 45
        lebar_area = lebar - kiri - kanan
        tinggi_area = tinggi - atas - bawah
        nilai_maks = max(max(b["saldo"] for b in tabel), max(b["biaya"] for b in tabel)) * 1.1

        def y_dari(nilai):
            return atas + tinggi_area - nilai / nilai_maks * tinggi_area

        # Garis bantu dan label sumbu Y (dalam juta rupiah)
        for i in range(6):
            nilai = nilai_maks * i / 5
            y = y_dari(nilai)
            k.create_line(kiri, y, lebar - kanan, y, fill="#E5E8EB")
            k.create_text(kiri - 8, y, text=f"{nilai / 1_000_000:,.0f} jt".replace(",", "."),
                          anchor="e", fill="#666", font=("Segoe UI", 8))

        jumlah = len(tabel)
        jarak = lebar_area / jumlah
        lebar_batang = max(min(jarak * 0.6, 40), 4)
        titik_biaya = []
        for i, b in enumerate(tabel):
            x_tengah = kiri + jarak * (i + 0.5)
            warna = self.WARNA_HIJAU if b["saldo"] >= b["biaya"] else self.WARNA_UTAMA
            k.create_rectangle(x_tengah - lebar_batang / 2, y_dari(b["saldo"]),
                               x_tengah + lebar_batang / 2, y_dari(0), fill=warna, outline="")
            if jumlah <= 20 or i % 2 == 0:
                k.create_text(x_tengah, y_dari(0) + 12, text=str(b["tahun"]),
                              fill="#666", font=("Segoe UI", 8))
            titik_biaya.append((x_tengah, y_dari(b["biaya"])))

        # Garis biaya pendidikan (inflasi)
        if len(titik_biaya) > 1:
            k.create_line(*[c for t in titik_biaya for c in t], fill=self.WARNA_MERAH, width=2)
        for x, y in titik_biaya:
            k.create_oval(x - 3, y - 3, x + 3, y + 3, fill=self.WARNA_MERAH, outline="")

        k.create_line(kiri, y_dari(0), lebar - kanan, y_dari(0), fill="#999")
        k.create_text(kiri + lebar_area / 2, tinggi - 12, text="Tahun ke-", fill="#666",
                      font=("Segoe UI", 9))

        # Keterangan (legenda)
        k.create_rectangle(kiri, 14, kiri + 12, 26, fill=self.WARNA_UTAMA, outline="")
        k.create_text(kiri + 18, 20, text="Saldo tabungan", anchor="w", font=("Segoe UI", 9))
        k.create_rectangle(kiri + 130, 14, kiri + 142, 26, fill=self.WARNA_HIJAU, outline="")
        k.create_text(kiri + 148, 20, text="Saldo sudah cukup", anchor="w", font=("Segoe UI", 9))
        k.create_line(kiri + 275, 20, kiri + 295, 20, fill=self.WARNA_MERAH, width=2)
        k.create_text(kiri + 301, 20, text="Perkiraan biaya pendidikan", anchor="w",
                      font=("Segoe UI", 9))

    def reset(self):
        self.var_nama.set("")
        self.var_usia.set("2")
        self.var_jenjang.set("Kuliah (S1)")
        self.var_inflasi.set(str(INFLASI_DEFAULT))
        self.var_awal.set("5.000.000")
        self.var_setoran.set("500.000")
        self.var_bunga.set(str(BUNGA_DEFAULT))
        self.isi_biaya_default()
        self.hasil_terakhir = self.data_terakhir = None
        self.label_status.config(text="Isi data lalu tekan 'Hitung Simulasi'", fg="#555")
        self.label_ringkasan.config(text="")
        self.tabel.delete(*self.tabel.get_children())
        self.gambar_grafik()

    def simpan(self):
        if self.hasil_terakhir is None:
            messagebox.showinfo("Belum ada hasil", "Lakukan perhitungan terlebih dahulu.")
            return
        lokasi = filedialog.asksaveasfilename(
            defaultextension=".txt", filetypes=[("File teks", "*.txt")],
            initialfile=f"simulasi_{self.data_terakhir['nama'].replace(' ', '_')}.txt")
        if not lokasi:
            return
        with open(lokasi, "w", encoding="utf-8") as f:
            f.write(buat_laporan(self.data_terakhir, self.hasil_terakhir))
        messagebox.showinfo("Tersimpan", f"Hasil simulasi disimpan di:\n{lokasi}")


def buat_laporan(d, h):
    """Menyusun teks laporan hasil simulasi untuk disimpan ke file."""
    garis = "=" * 78
    isi = [
        garis, "LAPORAN SIMULASI TABUNGAN PENDIDIKAN ANAK", garis,
        f"Nama anak              : {d['nama']}",
        f"Usia sekarang          : {d['usia_anak']} tahun",
        f"Target jenjang         : {d['jenjang']} (usia masuk {d['usia_masuk']} tahun)",
        f"Biaya masuk saat ini   : {format_rupiah(d['biaya_sekarang'])}",
        f"Inflasi pendidikan     : {d['inflasi']}% per tahun",
        f"Tabungan awal          : {format_rupiah(d['tabungan_awal'])}",
        f"Setoran per bulan      : {format_rupiah(d['setoran'])}",
        f"Bunga tabungan         : {d['bunga']}% per tahun",
        "-" * 78,
        f"Lama menabung          : {h['lama']} tahun",
        f"Perkiraan biaya nanti  : {format_rupiah(h['target'])}",
        f"Perkiraan saldo akhir  : {format_rupiah(h['saldo_akhir'])}",
        f"Status                 : {'CUKUP' if h['cukup'] else 'KURANG'} ({format_rupiah(abs(h['selisih']))})",
        f"Setoran ideal/bulan    : {format_rupiah(h['setoran_ideal'])}",
        garis,
        f"{'Tahun':>5} {'Usia':>5} {'Total Setoran':>17} {'Saldo':>17} {'Biaya':>17}",
    ]
    for b in h["tabel"]:
        isi.append(f"{b['tahun']:>5} {d['usia_anak'] + b['tahun']:>5} "
                   f"{format_rupiah(b['total_setoran']):>17} {format_rupiah(b['saldo']):>17} "
                   f"{format_rupiah(b['biaya']):>17}")
    isi.append(garis)
    return "\n".join(isi) + "\n"


# ===============================================================
# PROGRAM UTAMA
# ===============================================================
if __name__ == "__main__":
    jendela = tk.Tk()
    AplikasiTabungan(jendela)
    jendela.mainloop()
