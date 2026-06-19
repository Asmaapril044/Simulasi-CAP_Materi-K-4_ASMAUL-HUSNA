"""
network.py — Simulasi jaringan dan partisi
Simulasi Teorema CAP — Kelompok 4
"""

import time
from shared import logger


class NetworkPartition:
    """
    Mensimulasikan gangguan jaringan (network partition) antar node.
    Partition adalah kondisi di mana komunikasi antara dua atau lebih node terputus.
    """

    def __init__(self):
        self.partitioned_nodes = set()  # Node yang terisolasi dari jaringan utama
        self.partition_active = False
        self.partition_start = None

    def create_partition(self, node_ids: list):
        """
        Membuat partisi jaringan — memutus node tertentu dari jaringan utama.
        Analogi: koneksi antara data center Jakarta dan Surabaya terputus.
        """
        self.partitioned_nodes = set(node_ids)
        self.partition_active = True
        self.partition_start = time.time()
        logger.warning(f"PARTISI JARINGAN AKTIF! Node terisolasi: {node_ids}")
        logger.info("Simulasi: Koneksi antara DC Jakarta ↔ DC Surabaya terputus")

    def heal_partition(self):
        """Pulihkan jaringan — semua node kembali terhubung."""
        duration = round(time.time() - self.partition_start, 2) if self.partition_start else 0
        self.partitioned_nodes = set()
        self.partition_active = False
        self.partition_start = None
        logger.success(f"Jaringan pulih setelah {duration} detik simulasi")

    def is_partitioned(self, node_id: str) -> bool:
        """Cek apakah node tertentu sedang dalam kondisi partisi."""
        return self.partition_active and node_id in self.partitioned_nodes

    def can_communicate(self, node_a: str, node_b: str) -> bool:
        """
        Cek apakah dua node bisa berkomunikasi.
        Jika salah satu ada di partisi, komunikasi tidak bisa dilakukan.
        """
        if not self.partition_active:
            return True
        a_isolated = node_a in self.partitioned_nodes
        b_isolated = node_b in self.partitioned_nodes
        # Keduanya di partisi: bisa komunikasi antar sesama
        # Salah satu di partisi: TIDAK bisa komunikasi
        return not (a_isolated ^ b_isolated)
