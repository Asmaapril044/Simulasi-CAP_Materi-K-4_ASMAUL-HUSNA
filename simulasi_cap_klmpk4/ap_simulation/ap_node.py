"""
ap_node.py — Node dengan model AP (Availability + Partition Tolerance)
Gaya: Apache Cassandra

Perilaku:
- Setiap node bisa menerima baca DAN tulis (no single primary)
- Saat partisi, node tetap melayani dengan data lokalnya
- Data akhirnya akan sinkron setelah partisi sembuh (Eventual Consistency)
- Analogi: Halaman rekomendasi tiket & katalog artis tetap tampil walau data terlambat

Kelompok 4 — Scalable Systems Design
"""

import time
from shared.node import Node
from shared import logger


class APNode(Node):
    """
    Node AP (Availability-first).
    Meniru perilaku Apache Cassandra — setiap node setara (peer-to-peer).
    """

    def __init__(self, node_id: str, datacenter: str = "DC-Jakarta"):
        super().__init__(node_id, role="peer")
        self.datacenter = datacenter
        self.version_vector = {}    # Lacak versi data tiap key
        self.gossip_queue = []      # Antrian data yang perlu disebarkan (gossip protocol)

    def write(self, key: str, value, network=None, all_nodes=None) -> dict:
        """
        Operasi tulis AP:
        - Selalu diterima secara lokal (availability terjaga)
        - Gossip ke node lain jika bisa (eventual consistency)
        - Jika node lain tidak bisa dijangkau, data diantrekan untuk nanti
        """
        if not self.is_online:
            return {"success": False, "error": "Node offline", "node": self.node_id}

        # Simpan lokal dulu (selalu berhasil)
        self.local_write(key, value)
        version = self.version_vector.get(key, 0) + 1
        self.version_vector[key] = version

        # Gossip ke node lain
        gossip_success = []
        gossip_queued = []

        if all_nodes:
            for node in all_nodes:
                if node.node_id == self.node_id:
                    continue
                if network and not network.can_communicate(self.node_id, node.node_id):
                    # Tidak bisa dijangkau, masukkan antrian gossip
                    gossip_queued.append(node.node_id)
                    node.gossip_queue.append({"key": key, "value": value, "version": version})
                else:
                    node.local_write(key, value)
                    node.version_vector[key] = version
                    gossip_success.append(node.node_id)

        return {
            "success": True,          # ← SELALU berhasil (AP philosophy)
            "node": self.node_id,
            "datacenter": self.datacenter,
            "key": key,
            "value": value,
            "version": version,
            "gossiped_to": gossip_success,
            "queued_for_sync": gossip_queued,
            "availability_maintained": True,
            "timestamp": time.strftime("%H:%M:%S"),
            "note": "Eventual Consistency — data akan sinkron setelah partisi pulih" if gossip_queued else "Semua node tersinkron"
        }

    def read(self, key: str, network=None) -> dict:
        """
        Operasi baca AP:
        - Selalu baca dari lokal (availability terjaga)
        - Data mungkin belum terbaru saat partisi (stale data)
        """
        if not self.is_online:
            return {"success": False, "error": "Node offline", "node": self.node_id}

        value = self.local_read(key)
        version = self.version_vector.get(key, 0)
        is_partitioned = network.is_partitioned(self.node_id) if network else False

        return {
            "success": True,          # ← SELALU berhasil (AP philosophy)
            "node": self.node_id,
            "datacenter": self.datacenter,
            "key": key,
            "value": value,
            "version": version,
            "possibly_stale": is_partitioned,
            "availability_maintained": True,
            "timestamp": time.strftime("%H:%M:%S")
        }

    def flush_gossip_queue(self, all_nodes):
        """Kirim semua data yang tertunda saat koneksi pulih."""
        flushed = []
        for item in self.gossip_queue:
            for node in all_nodes:
                if node.node_id != self.node_id:
                    curr_version = node.version_vector.get(item["key"], -1)
                    if item["version"] > curr_version:
                        node.local_write(item["key"], item["value"])
                        node.version_vector[item["key"]] = item["version"]
                        flushed.append((node.node_id, item["key"]))
        self.gossip_queue.clear()
        return flushed
