"""
ap_cluster.py — Cluster 3 node AP (Apache Cassandra style)
Simulasi Teorema CAP — Kelompok 4

Topologi (Peer-to-Peer, tidak ada single primary):
  [cassandra-node1: PEER/Jakarta] ←→ [cassandra-node2: PEER/Surabaya] ←→ [cassandra-node3: PEER/Bali]
"""

import time
from ap_simulation.ap_node import APNode
from shared.network import NetworkPartition
from shared import logger


class APCluster:
    """
    Cluster tiga node dengan model AP.
    Meniru Apache Cassandra — semua node setara, tidak ada primary.
    """

    def __init__(self):
        self.nodes = {
            "cassandra-node1": APNode("cassandra-node1", datacenter="DC-Jakarta"),
            "cassandra-node2": APNode("cassandra-node2", datacenter="DC-Surabaya"),
            "cassandra-node3": APNode("cassandra-node3", datacenter="DC-Bali"),
        }
        self.network = NetworkPartition()
        self._seed_initial_data()

    def _seed_initial_data(self):
        """Isi data awal: katalog konser dan rekomendasi artis."""
        initial = {
            "katalog:COLD-2025": {
                "artis": "Coldplay", "venue": "GBK Jakarta",
                "tanggal": "2025-11-15", "status": "Tersedia"
            },
            "rekomendasi:user-1001": {
                "user_id": "1001", "saran": ["Coldplay", "Ed Sheeran", "Billie Eilish"],
                "last_updated": "2025-01-01 08:00"
            },
            "rekomendasi:user-1002": {
                "user_id": "1002", "saran": ["The Weeknd", "Taylor Swift"],
                "last_updated": "2025-01-01 08:00"
            },
        }
        for key, val in initial.items():
            for node in self.nodes.values():
                node.local_write(key, val)
                node.version_vector[key] = 1

    def write(self, key: str, value, via_node: str = "cassandra-node1") -> dict:
        """Tulis ke cluster via node tertentu (semua node bisa menerima tulis)."""
        node = self.nodes.get(via_node, list(self.nodes.values())[0])
        return node.write(key, value, network=self.network, all_nodes=list(self.nodes.values()))

    def read(self, key: str, from_node: str = "cassandra-node1") -> dict:
        """Baca dari node tertentu."""
        node = self.nodes.get(from_node, list(self.nodes.values())[0])
        return node.read(key, network=self.network)

    def create_partition(self, isolated_nodes: list):
        """Buat partisi jaringan."""
        self.network.create_partition(isolated_nodes)

    def heal_partition(self):
        """Pulihkan partisi dan lakukan eventual consistency."""
        self.network.heal_partition()
        # Flush semua gossip queue yang tertunda
        all_nodes = list(self.nodes.values())
        for node in all_nodes:
            flushed = node.flush_gossip_queue(all_nodes)
            if flushed:
                logger.success(f"Gossip dari {node.node_id}: {len(flushed)} record sinkron")

    def status(self):
        """Tampilkan status semua node."""
        print()
        for nid, node in self.nodes.items():
            partitioned = self.network.is_partitioned(nid)
            part_label = " [TERISOLASI]" if partitioned else ""
            pending = len(node.gossip_queue)
            pending_label = f" | {pending} tulis tertunda" if pending > 0 else ""
            records = len(node.data_store)
            logger.info(
                f"🔵🌐 {nid} (PEER/{node.datacenter}){part_label} — "
                f"{records} record{pending_label}"
            )
