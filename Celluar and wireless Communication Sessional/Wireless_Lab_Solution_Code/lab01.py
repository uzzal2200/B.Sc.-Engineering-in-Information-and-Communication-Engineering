# Lab 1 - Wireless spectrum and system comparison
import numpy as np
import matplotlib.pyplot as plt

c = 3e8
# name, f_low (MHz), f_high (MHz), centre (MHz), BW, peak rate, range, duplex, access, class, topology
systems = [
    ("GSM-900",          880,   960,   900,  "200 kHz",  "9.6-270 kbps", "1-35 km",  "FDD",     "TDMA/FDMA", "Voice",  "Infrastructure"),
    ("UMTS (Band 1)",    1920,  2170,  2100, "5 MHz",    "2-42 Mbps",    "1-10 km",  "FDD",     "WCDMA",     "Voice+data", "Infrastructure"),
    ("LTE (Band 3)",     1710,  1880,  1800, "1.4-20 MHz", "300 Mbps (Cat 5)", "1-10 km", "FDD/TDD", "OFDMA/SC-FDMA", "Data", "Infrastructure"),
    ("5G NR FR1 (n78)",  3300,  3800,  3500, "up to 100 MHz", "~2-4 Gbps", "0.5-3 km", "TDD",  "OFDMA",     "Data",   "Infrastructure"),
    ("5G NR FR2 (n258)", 24250, 27500, 26000,"up to 400 MHz", "~10-20 Gbps", "100-300 m", "TDD", "OFDMA",   "Data",   "Infrastructure"),
    ("Wi-Fi 6 (2.4 GHz)",2400,  2483.5,2440, "20/40 MHz","574 Mbps",     "30-50 m",  "TDD",     "OFDMA/CSMA-CA", "Data", "Infrastructure/ad hoc"),
    ("Wi-Fi 6 (5 GHz)",  5150,  5850,  5500, "20-160 MHz","9.6 Gbps",    "20-40 m",  "TDD",     "OFDMA/CSMA-CA", "Data", "Infrastructure/ad hoc"),
    ("Bluetooth (BR/LE)",2400,  2483.5,2440, "1-2 MHz",  "1-3 Mbps",     "10-100 m", "TDD",     "FHSS",      "Data",   "Ad hoc (piconet)"),
    ("Zigbee (802.15.4)",2400,  2483.5,2440, "2 MHz",    "250 kbps",     "10-100 m", "TDD",     "CSMA-CA",   "Data",   "Mesh"),
]

print(f"{'System':20s} {'fc(MHz)':>8s} {'lambda(m)':>10s} {'FSPL@1km(dB)':>13s}")
for s in systems:
    fc = s[3] * 1e6
    lam = c / fc
    fspl = 20 * np.log10(4 * np.pi * 1000 / lam)
    print(f"{s[0]:20s} {s[3]:8.0f} {lam:10.4f} {fspl:13.1f}")

fig, ax = plt.subplots(figsize=(8, 4.2))
for i, s in enumerate(systems):
    ax.barh(i, s[2] - s[1], left=s[1], height=0.5, color="tab:blue")
    ax.text(s[2] * 1.08, i, f"{s[1]:g}-{s[2]:g} MHz", va="center", fontsize=8)
ax.set_xscale("log"); ax.set_xlim(100, 1e5)
ax.set_yticks(range(len(systems))); ax.set_yticklabels([s[0] for s in systems], fontsize=8)
ax.invert_yaxis(); ax.set_xlabel("Frequency (MHz, log scale)")
ax.set_title("Operating bands of current wireless systems"); ax.grid(True, which="both", axis="x", alpha=0.3)
plt.tight_layout(); plt.savefig("lab01_bands.png", dpi=150)
