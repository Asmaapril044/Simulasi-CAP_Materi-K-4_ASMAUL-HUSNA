"""
node.py — Kelas dasar Node terdistribusi
Simulasi Teorema CAP — Kelompok 4
"""

import time
import copy


class Node:
    """
    Merepresentasikan satu node (server) dalam sistem terdistribusi.
    Digunakan sebagai dasar untuk CP Node dan AP Node.
    """

    def __init__(self, node_id: str, role: str = "replica"):
        self.node_id = node_id
        self.role = role          # "primary" atau "replica"
        self.data_store = {}      # Penyimpanan data lokal (key-value)
        self.is_online = True     # Status koneksi node
        self.last_sync = time.time()
        self.write_log = []       # Log semua operasi tulis

    def local_read(self, key: str):
        """Baca data lokal dari node ini (tanpa sinkronisasi)."""
        return self.data_store.get(key, None)

    def local_write(self, key: str, value):
        """Tulis data ke penyimpanan lokal node ini."""
        self.data_store[key] = copy.deepcopy(value)
        self.write_log.append({
            "time": time.strftime("%H:%M:%S"),
            "op": "WRITE",
            "key": key,
            "value": value
        })
        self.last_sync = time.time()

    def get_status(self) -> dict:
        return {
            "node_id": self.node_id,
            "role": self.role,
            "online": self.is_online,
            "records": len(self.data_store),
            "last_sync": time.strftime("%H:%M:%S", time.localtime(self.last_sync))
        }

    def __repr__(self):
        status = "ONLINE" if self.is_online else "OFFLINE"
        return f"Node({self.node_id}, role={self.role}, status={status})"
