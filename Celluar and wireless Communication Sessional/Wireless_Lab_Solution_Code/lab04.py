# Lab 4 - Log-normal shadowing, path-loss exponent estimation, cell-edge coverage
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm

rng = np.random.default_rng(4)
fc = 900e6; lam = 3e8/fc; d0 = 100.0
PL0 = 20*np.log10(4*np.pi*d0/lam)            # free-space loss at d0 = 100 m
Pt = 43.0                                     # dBm (20 W)
n_true, sigma_true = 3.5, 8.0

d = rng.uniform(100, 5000, 500)
Pr = Pt - (PL0 + 10*n_true*np.log10(d/d0)) + sigma_true*rng.standard_normal(d.size)

# Least-squares fit: PL_meas - PL0 = 10 n log10(d/d0)
x = 10*np.log10(d/d0); y = Pt - Pr - PL0
n_hat = np.sum(x*y)/np.sum(x*x)
sigma_hat = np.sqrt(np.mean((y - n_hat*x)**2))
print(f"PL(d0) = {PL0:.2f} dB; n_hat = {n_hat:.3f} (true 3.5); sigma_hat = {sigma_hat:.2f} dB (true 8)")

# Coverage probability at cell edge R = 5 km
Q = norm.sf
R = 5000; gamma = -90.0
Pr_mean_edge = Pt - (PL0 + 10*n_true*np.log10(R/d0))
p_edge = Q((gamma - Pr_mean_edge)/sigma_true)
print(f"Mean Pr at 5 km = {Pr_mean_edge:.2f} dBm; P[Pr > -90 dBm] = {p_edge:.3f}")
for Lpen in [10, 15, 20]:
    p = Q((gamma - (Pr_mean_edge - Lpen))/sigma_true)
    print(f"  with {Lpen} dB penetration loss: P = {p:.3f}")

# Fade margin vs sigma
print("sigma  FM(90%)  FM(95%)")
for s in [4, 6, 8, 10, 12]:
    print(f"{s:5d}  {norm.isf(0.10)*s:7.2f}  {norm.isf(0.05)*s:7.2f}")

dd = np.logspace(2, np.log10(5000), 100)
plt.figure(figsize=(7.5, 4.2))
plt.semilogx(d, Pr, ".", ms=3, alpha=0.6, label="Simulated measurements")
plt.semilogx(dd, Pt - (PL0 + 10*n_true*np.log10(dd/d0)), "k", label="True mean (n = 3.5)")
plt.semilogx(dd, Pt - (PL0 + 10*n_hat*np.log10(dd/d0)), "r--", label=f"LS fit (n = {n_hat:.2f})")
plt.axhline(gamma, color="g", ls=":", label="Threshold -90 dBm")
plt.xlabel("Distance (m)"); plt.ylabel("Received power (dBm)"); plt.title("Log-distance path loss with 8 dB log-normal shadowing")
plt.grid(True, which="both", alpha=0.3); plt.legend(fontsize=8); plt.tight_layout(); plt.savefig("lab04_shadowing.png", dpi=150)
