"""Analytical (NOT measured) model of TCP throughput under delay and loss.
Throughput = min(line rate, window/RTT, Mathis: 1.22*MSS/(RTT*sqrt(p)))
"""
from math import sqrt
LINE, MSS, WINDOW = 100e6, 1460 * 8, 256 * 1024 * 8   # bit/s, bits, bits

print("delay_ms loss_% throughput_Mbps time_for_100MB_s")
for delay in (20, 80, 150):
    rtt = delay / 1000
    for loss in (0, 1, 3):
        rate = min(LINE * MSS / (1538 * 8), WINDOW / rtt)
        if loss:
            rate = min(rate, 1.22 * MSS / (rtt * sqrt(loss / 100)))
        print(f"{delay:8} {loss:6} {rate/1e6:15.2f} {800e6/rate:16.0f}")
