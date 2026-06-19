"""
cp_node.py — Node dengan model CP (Consistency + Partition Tolerance)
Gaya: MongoDB Replica Set

Perilaku:
- Hanya PRIMARY yang boleh menerima penulisan
- Jika primary tidak bisa dijangkau saat partisi → TOLAK penulisan
- Lebih memilih menolak request daripada memberikan data tidak konsisten
- Analogi: Sistem stok tiket yang tidak boleh overselling

Kelompok 4 — Scalable Systems Design
"""

import time
from shared.node import Node
from shared import logger


class CPNode(Node):
    """
    Node CP (Consistency-first).
    Meniru perilaku MongoDB dalam mode replica set.
    """

    def __init__(self, node_id: str, role: str = "replica"):
        super().__init__(node_id, role)
        self.pending_writes = []    # Antrian tulis yang ditolak saat partisi
        self.consistency_errors = 0

    def write(self, key: str, value, network=None, all_nodes=None) -> dict:
        """
        Operasi tulis CP:
        - Jika PRIMARY dan jaringan normal → tulis ke semua node (sinkron)
        - Jika ada partisi → TOLAK penulisan untuk menjaga konsistensi
        """
        if self.role != "primary":
            return {
                "success": False,
                "error": "MongoServerError: not primary — Hanya node PRIMARY yang bisa menerima penulisan",
                "node": self.node_id,
                "consistency_maintained": True
            }

        # Cek apakah primary bisa berkomunikasi dengan mayoritas node
        if network and network.partition_active:
            reachable = self._count_reachable(network, all_nodes)
            total = len(all_nodes) if all_nodes else 1
            majority = (total // 2) + 1

            if reachable < majority:
                self.consistency_errors += 1
                return {
                    "success": False,
                    "error": (
                        f"MongoServerError: not primary — "
                        f"Tidak dapat menjangkau mayoritas node "
                        f"({reachable}/{total} node tersedia, butuh {majority})"
                    ),
                    "node": self.node_id,
                    "consistency_maintained": True,
                    "trade_off": "Availability dikorbankan demi Consistency"
                }

        # Tulis ke primary dulu
        self.local_write(key, value)

        # Replikasi sinkron ke semua replica yang terjangkau
        replicated_to = []
        failed_replication = []

        if all_nodes:
            for node in all_nodes:
                if node.node_id == self.node_id:
                    continue
                if network and not network.can_communicate(self.node_id, node.node_id):
                    failed_replication.append(node.node_id)
                    continue
                node.local_write(key, value)
                replicated_to.append(node.node_id)

        return {
            "success": True,
            "node": self.node_id,
            "key": key,
            "value": value,
            "replicated_to": replicated_to,
            "failed_replication": failed_replication,
            "consistency_maintained": True,
            "timestamp": time.strftime("%H:%M:%S")
        }

    def read(self, key: str, network=None) -> dict:
        """
        Operasi baca CP:
        - Selalu baca dari primary (jaminan data terbaru)
        - Jika primary tidak tersedia → tolak baca
        """
        if not self.is_online:
            return {
                "success": False,
                "error": "Node tidak tersedia",
                "node": self.node_id
            }

        value = self.local_read(key)
        return {
            "success": True,
            "node": self.node_id,
            "key": key,
            "value": value,
            "source": "primary" if self.role == "primary" else "replica",
            "consistent": True,
            "timestamp": time.strftime("%H:%M:%S")
        }

    def _count_reachable(self, network, all_nodes) -> int:
        """Hitung berapa node yang bisa dijangkau dari primary ini."""
        count = 1  # Diri sendiri
        for node in all_nodes:
            if node.node_id != self.node_id:
                if network.can_communicate(self.node_id, node.node_id):
                    count += 1
        return count
