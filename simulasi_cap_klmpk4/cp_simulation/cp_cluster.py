"""
cp_cluster.py — Cluster 3 node CP (MongoDB Replica Set style)
Simulasi Teorema CAP — Kelompok 4

Topologi:
  [mongo-node1: PRIMARY] ←→ [mongo-node2: REPLICA] ←→ [mongo-node3: REPLICA]
  DC Jakarta                   DC Surabaya               DC Bali
"""

from cp_simulation.cp_node import CPNode
from shared.network import NetworkPartition
from shared import logger
import time


class CPCluster:
    """
    Cluster tiga node dengan model CP.
    Meniru MongoDB Replica Set dengan satu primary dan dua replica.
    """

    def __init__(self):
        self.nodes = {
            "mongo-node1": CPNode("mongo-node1", role="primary"),
            "mongo-node2": CPNode("mongo-node2", role="replica"),
            "mongo-node3": CPNode("mongo-node3", role="replica"),
        }
        self.primary = self.nodes["mongo-node1"]
        self.network = NetworkPartition()
        self._seed_initial_data()

    def _seed_initial_data(self):
        """Isi data awal: stok tiket konser."""
        initial = {
            "tiket:COLD-VIP-001": {"jenis": "VIP", "artis": "Coldplay", "stok": 100, "harga": 2500000},
            "tiket:COLD-CAT1-001": {"jenis": "Cat-1", "artis": "Coldplay", "stok": 500, "harga": 1500000},
            "tiket:COLD-CAT2-001": {"jenis": "Cat-2", "artis": "Coldplay", "stok": 1000, "harga": 800000},
        }
        for key, val in initial.items():
            for node in self.nodes.values():
                node.local_write(key, val)

    def write(self, key: str, value) -> dict:
        """Tulis ke cluster via primary node."""
        return self.primary.write(
            key, value,
            network=self.network,
            all_nodes=list(self.nodes.values())
        )

    def read(self, key: str, from_node: str = "mongo-node1") -> dict:
        """Baca dari node tertentu."""
        node = self.nodes.get(from_node, self.primary)
        return node.read(key, network=self.network)

    def create_partition(self, isolated_nodes: list):
        """Buat partisi jaringan."""
        for nid in isolated_nodes:
            if nid in self.nodes:
                self.nodes[nid].is_online = True  # Node masih nyala, tapi terisolasi
        self.network.create_partition(isolated_nodes)

    def heal_partition(self):
        """Pulihkan partisi dan sinkronkan data."""
        self.network.heal_partition()
        self._resync_all()

    def _resync_all(self):
        """Sinkronkan semua node ke data primary (eventual recovery)."""
        primary_data = dict(self.primary.data_store)
        for nid, node in self.nodes.items():
            if nid != self.primary.node_id:
                node.data_store.update(primary_data)
                node.last_sync = time.time()
        logger.success("Semua node telah disinkronkan ke data primary")

    def status(self):
        """Tampilkan status semua node."""
        print()
        for nid, node in self.nodes.items():
            partitioned = self.network.is_partitioned(nid)
            part_label = " [TERISOLASI]" if partitioned else ""
            role_color = "🟢" if node.role == "primary" else "🔵"
            online_icon = "🌐" if node.is_online else "💀"
            records = len(node.data_store)
            logger.info(f"{role_color}{online_icon} {nid} ({node.role.upper()}){part_label} — {records} record")
