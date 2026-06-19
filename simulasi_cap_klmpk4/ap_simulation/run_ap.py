"""
run_ap.py — Simulasi utama sistem AP (Availability + Partition Tolerance)
Studi Kasus: Sistem Rekomendasi & Katalog Konser "TiketKita" — Model Cassandra

Skenario:
  Saat partisi jaringan terjadi, sistem AP tetap menampilkan data katalog konser
  dan rekomendasi kepada pengguna meski data mungkin sedikit terlambat (stale).
  Setelah partisi pulih, data akan sinkron secara otomatis (eventual consistency).

Kelompok 4 — Scalable Systems Design
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import time
from ap_simulation.ap_cluster import APCluster
from shared import logger


def run_ap_simulation():
    logger.header("SIMULASI AP (Availability + Partition Tolerance)")
    logger.info("Model: Apache Cassandra (Peer-to-Peer)")
    logger.info("Kasus: Katalog & Rekomendasi Tiket Konser 'TiketKita'")
    logger.info("Topologi: cassandra-node1 (Jakarta) | cassandra-node2 (Surabaya) | cassandra-node3 (Bali)")

    cluster = APCluster()

    # ─────────────────────────────────────────────────────
    # FASE 1: Kondisi Normal
    # ─────────────────────────────────────────────────────
    logger.section("FASE 1: Kondisi Normal (Jaringan Stabil)")
    logger.info("Admin memperbarui info konser dan rekomendasi pengguna...")

    # Update katalog konser
    result = cluster.write(
        "katalog:COLD-2025",
        {"artis": "Coldplay", "venue": "GBK Jakarta", "tanggal": "2025-11-15",
         "status": "Hampir Habis", "sisa_tiket": 50},
        via_node="cassandra-node1"
    )
    logger.node_log("cassandra-node1", f"Update katalog BERHASIL | Gossip ke: {result['gossiped_to']}", ok=True)

    # Update rekomendasi
    result2 = cluster.write(
        "rekomendasi:user-1001",
        {"user_id": "1001", "saran": ["Coldplay", "Imagine Dragons", "Linkin Park"],
         "last_updated": time.strftime("%Y-%m-%d %H:%M")},
        via_node="cassandra-node2"
    )
    logger.node_log("cassandra-node2", f"Update rekomendasi BERHASIL | Gossip ke: {result2['gossiped_to']}", ok=True)

    # Verifikasi
    logger.info("\nVerifikasi data di semua node:")
    for node_id in cluster.nodes:
        r = cluster.read("katalog:COLD-2025", from_node=node_id)
        status = r["value"]["status"] if r["value"] else "N/A"
        logger.node_log(node_id, f"Status konser = '{status}' (v{r['version']})", ok=True)

    cluster.status()
    logger.pause(0.5)

    # ─────────────────────────────────────────────────────
    # FASE 2: Partisi Jaringan
    # ─────────────────────────────────────────────────────
    logger.separator()
    logger.section("FASE 2: Partisi Jaringan (DC Surabaya Terputus)")
    logger.warning("Mensimulasikan: cassandra-node2 (DC Surabaya) terisolasi dari jaringan!")

    cluster.create_partition(["cassandra-node2"])
    cluster.status()

    # Tulis dari node yang terisolasi (node2 Surabaya)
    logger.info("\nPengguna di Surabaya memperbarui preferensi saat partisi:")
    result = cluster.write(
        "rekomendasi:user-1002",
        {"user_id": "1002", "saran": ["Slipknot", "Metallica", "Deftones"],
         "last_updated": time.strftime("%Y-%m-%d %H:%M")},
        via_node="cassandra-node2"
    )
    logger.node_log(
        "cassandra-node2",
        f"Tulis BERHASIL (AP selalu accept!) | Gossip tertunda: {result['queued_for_sync']}",
        ok=True
    )
    logger.warning(f"  {result['note']}")

    # Tulis dari Jakarta
    result2 = cluster.write(
        "katalog:COLD-2025",
        {"artis": "Coldplay", "venue": "GBK Jakarta", "tanggal": "2025-11-15",
         "status": "SOLD OUT", "sisa_tiket": 0},
        via_node="cassandra-node1"
    )
    logger.node_log(
        "cassandra-node1",
        f"Update SOLD OUT BERHASIL | Gossip ke: {result2['gossiped_to']} | Tertunda: {result2['queued_for_sync']}",
        ok=True
    )

    # Baca dari node terisolasi — data STALE!
    logger.info("\nPengguna di Surabaya membuka halaman konser (dari node terisolasi):")
    r = cluster.read("katalog:COLD-2025", from_node="cassandra-node2")
    logger.node_log(
        "cassandra-node2",
        f"Baca BERHASIL (AP!) | Status = '{r['value']['status']}' | "
        f"Data terlambat (stale)? {'YA ⚠️' if r['possibly_stale'] else 'TIDAK'}",
        ok=True
    )
    logger.warning("  Data lama: status 'Hampir Habis' padahal sebenarnya sudah 'SOLD OUT'")
    logger.info("  → Ini adalah trade-off AP: Eventual Consistency")

    # Baca dari Jakarta (data terbaru)
    r2 = cluster.read("katalog:COLD-2025", from_node="cassandra-node1")
    logger.node_log(
        "cassandra-node1",
        f"Baca BERHASIL | Status = '{r2['value']['status']}' (data terbaru ✅)",
        ok=True
    )

    logger.info("\nPercobaan baca dari semua node saat partisi:")
    for node_id in cluster.nodes:
        r = cluster.read("katalog:COLD-2025", from_node=node_id)
        stale = "⚠️ STALE" if r["possibly_stale"] else "✅ TERBARU"
        status = r["value"]["status"] if r["value"] else "N/A"
        logger.node_log(node_id, f"✅ Berhasil diakses | status='{status}' | {stale}", ok=True)

    logger.success("AP: Semua node tetap memberikan respons walau partisi aktif!")

    cluster.status()
    logger.pause(0.5)

    # ─────────────────────────────────────────────────────
    # FASE 3: Pemulihan & Eventual Consistency
    # ─────────────────────────────────────────────────────
    logger.separator()
    logger.section("FASE 3: Pemulihan Jaringan & Eventual Consistency")

    cluster.heal_partition()

    logger.info("\nVerifikasi data setelah eventual consistency:")
    for node_id in cluster.nodes:
        r = cluster.read("katalog:COLD-2025", from_node=node_id)
        stale = "⚠️ STALE" if r["possibly_stale"] else "✅ KONSISTEN"
        status = r["value"]["status"] if r["value"] else "N/A"
        logger.node_log(node_id, f"Status = '{status}' | {stale}", ok=True)

    cluster.status()

    # ─────────────────────────────────────────────────────
    # KESIMPULAN
    # ─────────────────────────────────────────────────────
    logger.separator()
    logger.section("KESIMPULAN SISTEM AP (Cassandra-style)")
    print()
    rows = [
        ["Fase Normal", "✅ Berhasil", "Gossip protocol menyebar data ke semua node"],
        ["Fase Partisi - Tulis", "✅ Selalu berhasil", "Node terima tulis lokal, antri gossip"],
        ["Fase Partisi - Baca", "✅ Selalu berhasil", "Data lokal dikembalikan (mungkin stale)"],
        ["Fase Recovery", "✅ Eventual sync", "Gossip tertunda dikirim, data akhirnya konsisten"],
    ]
    logger.result_table(["Fase", "Hasil", "Keterangan"], rows)

    logger.info("Prinsip AP: 'Lebih baik tampilkan data lama daripada tidak tampil sama sekali'")
    logger.info("Cocok untuk: Katalog konser, rekomendasi, search engine, media sosial")


if __name__ == "__main__":
    run_ap_simulation()
