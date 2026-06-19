"""
run_all.py — Jalankan semua simulasi CAP sekaligus
Teorema CAP: Consistency, Availability, Partition Tolerance
Studi Kasus: Platform Tiket Konser "TiketKita"

Kelompok 4 — Scalable Systems Design
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import time
from shared import logger
from cp_simulation.run_cp import run_cp_simulation
from ap_simulation.run_ap import run_ap_simulation


def print_banner():
    banner = r"""
  ╔══════════════════════════════════════════════════════════╗
  ║          SIMULASI TEOREMA CAP — MATERI KELOMPOK 4        ║
  ║         Scalable Systems Design                          ║
  ║  Nama : ASMAUL HUSNA                                     ║
  ║                                                          ║
  ║  Studi Kasus: Platform Tiket Konser "TiketKita"          ║
  ║  Model CP : MongoDB Replica Set (Pembelian Tiket)        ║
  ║  Model AP : Apache Cassandra (Katalog & Rekomendasi)     ║
  ╚══════════════════════════════════════════════════════════╝
"""
    from colorama import Fore, Style
    print(f"{Fore.CYAN}{Style.BRIGHT}{banner}{Style.RESET_ALL}")


def print_final_comparison():
    logger.header("PERBANDINGAN AKHIR: CP vs AP")
    print()
    
    rows = [
        ["Teknologi Referensi",    "MongoDB Replica Set",              "Apache Cassandra"],
        ["Arsitektur",             "Primary + Replica",                "Peer-to-Peer"],
        ["Respon saat Partisi",    "❌ Tolak penulisan (Error)",        "✅ Tetap layani (Success)"],
        ["Prioritas Utama",        "Konsistensi/Akurasi Data",         "Ketersediaan/Uptime"],
        ["Risiko Teknis",          "Downtime layanan sementara",       "Data stale (terlambat sinkron)"],
        ["Stok Tiket Oversold?",   "Tidak mungkin (aman)",             "Mungkin (perlu idempotency)"],
        ["Catalog & Rekomendasi",  "Down saat partisi",                "Tetap online (data lama OK)"],
        ["Cocok Untuk",            "Pembelian, Pembayaran, Bank",      "Katalog, Feed, Rekomendasi"],
        ["Eventual Consistency",   "Tidak (strong consistency)",       "Ya (setelah partisi pulih)"],
    ]

    from colorama import Fore, Style
    headers = ["Aspek", "CP (MongoDB-style)", "AP (Cassandra-style)"]
    col_widths = [max(len(str(h)), max(len(str(r[i])) for r in rows)) 
                  for i, h in enumerate(headers)]
    
    def row_str(row):
        return " | ".join(str(v).ljust(col_widths[i]) for i, v in enumerate(row))
    
    divider = "-+-".join("-" * w for w in col_widths)
    print(f"  {Fore.WHITE}{Style.BRIGHT}{row_str(headers)}{Style.RESET_ALL}")
    print(f"  {divider}")
    for row in rows:
        print(f"  {row_str(row)}")
    print()

    logger.info("Teorema CAP: Sistem terdistribusi TIDAK BISA menjamin ketiganya (C+A+P)")
    logger.info("saat terjadi Partition, sistem HARUS memilih: Consistency atau Availability")
    logger.info("")
    logger.info("TiketKita menggunakan KEDUANYA:")
    logger.info("  → CP (MongoDB) untuk modul transaksi tiket (anti-overselling)")
    logger.info("  → AP (Cassandra) untuk modul katalog & rekomendasi (high availability)")


def main():
    print_banner()
    time.sleep(1)

    # ── Simulasi CP ──────────────────────────────────────
    run_cp_simulation()
    
    logger.separator()
    logger.info("Melanjutkan ke Simulasi AP dalam 2 detik...")
    time.sleep(2)

    # ── Simulasi AP ──────────────────────────────────────
    run_ap_simulation()

    # ── Perbandingan ────────────────────────────────────
    logger.separator()
    print_final_comparison()

    logger.header("Simulasi Selesai — Kelompok 4 Scalable Systems Design")


if __name__ == "__main__":
    main()
