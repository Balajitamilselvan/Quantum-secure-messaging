# metrics/stats.py

import time
import dataclasses
from typing import List

@dataclasses.dataclass
class QKDSessionStats:
    timestamp: float
    qubit_count: int
    sifted_key_length: int
    final_key_length: int
    qber: float
    status: str

class MetricsCollector:
    def __init__(self):
        self.history: List[QKDSessionStats] = []

    def log_session(self, qubit_count: int, sifted_len: int, final_len: int, qber: float, status: str):
        stats = QKDSessionStats(
            timestamp=time.time(),
            qubit_count=qubit_count,
            sifted_key_length=sifted_len,
            final_key_length=final_len,
            qber=qber,
            status=status
        )
        self.history.append(stats)
        self._print_summary(stats)

    def _print_summary(self, stats: QKDSessionStats):
        print("\n" + "="*30)
        print("📊 QKD SESSION METRICS 📊")
        print("="*30)
        print(f"Timestamp:        {time.ctime(stats.timestamp)}")
        print(f"Qubits Sent:      {stats.qubit_count}")
        print(f"Sifted Key Len:   {stats.sifted_key_length} bits")
        print(f"Final Key Len:    {stats.final_key_length} bits")
        print(f"Quantum BER:      {stats.qber:.4f} ({stats.qber*100:.2f}%)")
        print(f"Channel Status:   {stats.status}")
        print("="*30 + "\n")

# Global singleton for simplicity
metrics = MetricsCollector()
