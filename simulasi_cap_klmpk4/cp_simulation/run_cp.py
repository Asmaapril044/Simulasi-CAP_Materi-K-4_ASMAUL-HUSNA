"""
run_cp.py — Simulasi utama sistem CP (Consistency + Partition Tolerance)
Studi Kasus: Sistem Pemesanan Tiket Konser "TiketKita" — Model MongoDB

Skenario:
  Pengguna membeli tiket Coldplay. Saat jaringan antara DC Jakarta dan DC Surabaya
  terputus, sistem CP menolak transaksi untuk mencegah overselling.

Kelompok 4 — Scalable Systems Design
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import time
from cp_simulation.cp_cluster import CPCluster
from shared import logger


def run_cp_simulation():
    logger.header("SIMULASI CP (Consistency + Partition Tolerance)")
    logger.info("Model: MongoDB Replica Set")
    logger.info("Kasus: Platform Tiket Konser 'TiketKita'")
    logger.info("Topologi: mongo-node1 (PRIMARY/Jakarta) | mongo-node2 (Replica/Surabaya) | mongo-node3 (Replica/Bali)")

    cluster = CPCluster()

    # ─────────────────────────────────────────────────────
    # FASE 1: Kondisi Normal
    # ─────────────────────────────────────────────────────
    logger.section("FASE 1: Kondisi Normal (Jaringan Stabil)")
    logger.info("3 pengguna membeli tiket Cat-2 secara berurutan...")

    for i in range(1, 4):
        # Kurangi stok
        stok_key = "tiket:COLD-CAT2-001"
        current = cluster.read(stok_key)["value"]
        new_value = dict(current)
        new_value["stok"] = current["stok"] - 1

        result = cluster.write(stok_key, new_value)
        if result["success"]:
            logger.success(
                f"Pembelian #{i} BERHASIL | "
                f"Stok tersisa: {new_value['stok']} | "
                f"Direplikasi ke: {result.get('replicated_to', [])}"
            )
        else:
            logger.error(f"Pembelian #{i} GAGAL: {result['error']}")
        time.sleep(0.3)

    # Verifikasi konsistensi
    logger.info("\nVerifikasi data di semua node:")
    for node_id in cluster.nodes:
        result = cluster.read("tiket:COLD-CAT2-001", from_node=node_id)
        stok = result["value"]["stok"] if result["value"] else "N/A"
        logger.node_log(node_id, f"Stok Cat-2 = {stok}", ok=True)

    cluster.status()
    logger.pause(0.5)

    # ─────────────────────────────────────────────────────
    # FASE 2: Partisi Jaringan
    # ─────────────────────────────────────────────────────
    logger.separator()
    logger.section("FASE 2: Partisi Jaringan (DC Jakarta ↔ DC Surabaya Terputus)")
    logger.warning("Mensimulasikan: kabel fiber antara Jakarta dan Surabaya putus!")

    cluster.create_partition(["mongo-node2"])  # node2 (Surabaya) terisolasi
    cluster.status()

    logger.info("\nPercobaan 5 pengguna membeli tiket VIP saat partisi:")
    for i in range(1, 6):
        stok_key = "tiket:COLD-VIP-001"
        current = cluster.read(stok_key)["value"]
        if current is None:
            logger.error(f"Pembelian VIP #{i}: Data tidak tersedia")
            continue

        new_value = dict(current)
        new_value["stok"] = current["stok"] - 1
        result = cluster.write(stok_key, new_value)

        if result["success"]:
            logger.node_log(
                "mongo-node1",
                f"Pembelian VIP #{i} BERHASIL (stok={new_value['stok']}) | "
                f"Replikasi ke: {result.get('replicated_to')}",
                ok=True
            )
        else:
            logger.node_log(
                "mongo-node1",
                f"Pembelian VIP #{i} DITOLAK: {result['error']}",
                ok=False
            )
            if "trade_off" in result:
                logger.warning(f"  Trade-off CP: {result['trade_off']}")
        time.sleep(0.2)

    # Percobaan tulis dari replica (seharusnya ditolak)
    logger.info("\nPercobaan tulis langsung ke REPLICA (mongo-node2):")
    replica = cluster.nodes["mongo-node2"]
    result = replica.write("tiket:COLD-CAT1-001", {"stok": 0})
    logger.node_log("mongo-node2", f"Hasil: {result['error']}", ok=False)
    logger.info("  ➜ Sistem CP menjaga agar hanya PRIMARY yang bisa menulis")

    cluster.status()
    logger.pause(0.5)

    # ─────────────────────────────────────────────────────
    # FASE 3: Pemulihan Jaringan
    # ─────────────────────────────────────────────────────
    logger.separator()
    logger.section("FASE 3: Pemulihan Jaringan & Sinkronisasi")

    cluster.heal_partition()

    logger.info("Verifikasi data setelah sinkronisasi:")
    for node_id in cluster.nodes:
        result = cluster.read("tiket:COLD-VIP-001", from_node=node_id)
        stok = result["value"]["stok"] if result["value"] else "N/A"
        logger.node_log(node_id, f"Stok VIP = {stok} (data konsisten ✅)", ok=True)

    cluster.status()

    # ─────────────────────────────────────────────────────
    # KESIMPULAN
    # ─────────────────────────────────────────────────────
    logger.separator()
    logger.section("KESIMPULAN SISTEM CP (MongoDB-style)")
    print()
    rows = [
        ["Fase Normal", "✅ Berhasil", "Semua node sinkron otomatis"],
        ["Fase Partisi", "❌ Tolak tulis", "Demi konsistensi stok tiket"],
        ["Fase Recovery", "✅ Sinkronisasi", "Data kembali konsisten di semua node"],
    ]
    logger.result_table(["Fase", "Hasil Tulis", "Keterangan"], rows)

    logger.info("Prinsip CP: 'Lebih baik layanan terhenti sementara")
    logger.info("            daripada ada pengguna yang dapat tiket tidak valid (oversold)'")
    logger.info("Cocok untuk: Sistem tiket, perbankan, payment gateway, data medis")


if __name__ == "__main__":
    run_cp_simulation()
