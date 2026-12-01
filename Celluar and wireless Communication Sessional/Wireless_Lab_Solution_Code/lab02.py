# Lab 2 - Free-space (Friis) and two-ray ground-reflection path loss
import numpy as np
import matplotlib.pyplot as plt

c = 3e8; fc = 900e6; lam = c / fc
Pt = 10.0; Gt = Gr = 1.0; ht = 50.0; hr = 1.5
d = np.logspace(0, np.log10(20e3), 4000)          # 1 m ... 20 km

def dBm(p): return 10 * np.log10(p / 1e-3)

# Friis free-space model
Pr_fs = Pt * Gt * Gr * (lam / (4 * np.pi * d)) ** 2

# Exact two-ray model (reflection coefficient Gamma = -1)
d_los = np.sqrt(d**2 + (ht - hr) ** 2)
d_ref = np.sqrt(d**2 + (ht + hr) ** 2)
dphi = 2 * np.pi * (d_ref - d_los) / lam
Pr_2ray = Pt * Gt * Gr * (lam / (4 * np.pi)) ** 2 * np.abs(np.exp(-1j*2*np.pi*d_los/lam)/d_los
                                                         - np.exp(-1j*2*np.pi*d_ref/lam)/d_ref) ** 2
# Large-distance approximation
Pr_approx = Pt * Gt * Gr * ht**2 * hr**2 / d**4

dc = 4 * ht * hr / lam            # last peak / breakpoint distance
dx = 4 * np.pi * ht * hr / lam    # where Friis and d^-4 asymptote intersect
print(f"lambda = {lam:.4f} m, dc = 4*ht*hr/lambda = {dc:.0f} m, 4*pi*ht*hr/lambda = {dx:.0f} m")
for dd in [100, 1000, 5000, 10000]:
    i = np.argmin(abs(d - dd))
    print(f"d={dd:6d} m  Friis={dBm(Pr_fs[i]):7.1f} dBm  2-ray exact={dBm(Pr_2ray[i]):7.1f} dBm  approx={dBm(Pr_approx[i]):7.1f} dBm")

# slopes (dB/decade)
def slope(P, d1, d2):
    i1, i2 = np.argmin(abs(d - d1)), np.argmin(abs(d - d2))
    return (dBm(P[i2]) - dBm(P[i1])) / np.log10(d2 / d1)
print(f"Friis slope: {slope(Pr_fs, 1e3, 1e4):.1f} dB/dec; two-ray slope beyond dc: {slope(Pr_2ray, 5e3, 2e4):.1f} dB/dec")

plt.figure(figsize=(8, 4.5))
plt.semilogx(d, dBm(Pr_2ray), lw=0.8, label="Two-ray (exact)")
plt.semilogx(d, dBm(Pr_fs), "--", label="Free space (Friis)")
plt.semilogx(d, dBm(Pr_approx), ":", lw=2, label=r"Approx. $P_t h_t^2 h_r^2/d^4$")
plt.axvline(dc, color="k", ls="-.", lw=1); plt.text(dc*1.1, 0, f"$d_c$={dc:.0f} m")
plt.ylim(-110, 30); plt.xlabel("Distance d (m)"); plt.ylabel("Received power (dBm)")
plt.title("Free-space vs two-ray model (fc = 900 MHz, ht = 50 m, hr = 1.5 m)")
plt.grid(True, which="both", alpha=0.3); plt.legend(); plt.tight_layout(); plt.savefig("lab02_tworay.png", dpi=150)

# effect of fc and ht on dc
for f in [900e6, 1.8e9, 3.5e9]:
    print(f"fc={f/1e9:.1f} GHz: dc(ht=30)={4*30*hr/(c/f):.0f} m, dc(ht=50)={4*50*hr/(c/f):.0f} m")
