# 🌐 Simulasi Teorema CAP — Kelompok 4
## Scalable Systems Design

**Studi Kasus: Sistem Pemesanan Tiket Konser Online**

---

## 📋 Deskripsi Kasus

Sebuah platform tiket konser online **"TiketKita"** melayani jutaan pengguna di seluruh Indonesia. Ketika konser artis terkenal dibuka, ribuan pengguna melakukan pembelian secara bersamaan. Sistem ini menggunakan arsitektur terdistribusi multi-node.

**Masalah:**  
Saat terjadi gangguan jaringan antara data center Jakarta dan Surabaya, sistem harus memilih antara:
- Menolak transaksi sementara demi **konsistensi stok tiket** (CP)
- Tetap melayani pengguna meski data **belum tersinkron** (AP)

---

## 🗂️ Struktur Program

```
simulasi_cap_klmpk4/
├── README.md
├── requirements.txt
├── run_all.py                   ← Jalankan semua simulasi sekaligus
│
├── shared/
│   ├── __init__.py
│   ├── node.py                  ← Kelas Node terdistribusi
│   ├── network.py               ← Simulasi jaringan & partisi
│   └── logger.py                ← Logging berwarna
│
├── cp_simulation/
│   ├── __init__.py
│   ├── cp_node.py               ← Node dengan prioritas CP (MongoDB-style)
│   ├── cp_cluster.py            ← Cluster 3 node CP
│   └── run_cp.py                ← Script utama simulasi CP
│
└── ap_simulation/
    ├── __init__.py
    ├── ap_node.py               ← Node dengan prioritas AP (Cassandra-style)
    ├── ap_cluster.py            ← Cluster 3 node AP
    └── run_ap.py                ← Script utama simulasi AP
```

---

## 🚀 Cara Menjalankan

### 1. Install Dependensi
```bash
pip install -r requirements.txt
```

### 2. Jalankan Semua Simulasi
```bash
python run_all.py
```

### 3. Jalankan Simulasi Terpisah
```bash
# Hanya CP (MongoDB-style)
python cp_simulation/run_cp.py

# Hanya AP (Cassandra-style)
python ap_simulation/run_ap.py
```

---

## 🎯 Skenario Simulasi

### Skenario: Pembelian Tiket Konser "Coldplay Jakarta 2025"

| Fase | Kondisi | CP (MongoDB) | AP (Cassandra) |
|------|---------|--------------|----------------|
| 1 | Normal | ✅ Tulis + Baca berhasil | ✅ Tulis + Baca berhasil |
| 2 | Partisi Jaringan | ❌ Tolak penulisan (Error) | ✅ Tetap layani (data lokal) |
| 3 | Pemulihan | ✅ Sinkron kembali | ✅ Eventual consistency |

---

## 📊 Trade-off yang Dijelaskan

### CP System (MongoDB-style)
- **Prioritas:** Konsistensi data tiket (tidak ada double-booking)
- **Risiko:** Layanan terhenti sementara saat partisi
- **Use case:** Cocok untuk sistem tiket (menghindari overselling)

### AP System (Cassandra-style)
- **Prioritas:** Layanan tetap online 24/7
- **Risiko:** Data stok tiket mungkin terlambat sinkron
- **Use case:** Cocok untuk tampilan katalog, rekomendasi

---

## 👥 Kelompok 4 — Scalable Systems Design

| Nama | NIM |
|------|-----|
| Al Hizra | 105841101523 |
| Hasriana | 105841107623 |
| Nurdian | 105841118923 |
| Sarlinda Sopalatu | 105841101423 |
| Wafiq Azizah | 105841120923 |
| Andi Naiva N. A | 105841122223 |
| Abdullah Sukriadi | 105841100423 |
