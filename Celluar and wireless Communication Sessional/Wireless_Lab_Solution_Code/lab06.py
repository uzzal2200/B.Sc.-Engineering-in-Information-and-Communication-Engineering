# Lab 6 - Frequency reuse, SIR and trunking (Erlang B)
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import brentq

rng = np.random.default_rng(6)

print(" N    Q=D/R  SIR(n=3)  SIR(n=3.5)  SIR(n=4)   [dB, i0 = 6]")
for N in [3, 4, 7, 12, 19]:
    Q = np.sqrt(3*N)
    print(f"{N:2d} {Q:7.2f} " + "".join(f"{10*np.log10(Q**n/6):10.2f}" for n in [3, 3.5, 4]))
for n in [3, 3.5, 4]:
    valid = [N for N in [3, 4, 7, 9, 12, 13, 16, 19, 21, 27] if 10*np.log10(np.sqrt(3*N)**n/6) >= 18]
    print(f"Smallest N for SIR >= 18 dB with n={n}: N = {valid[0]}")

# Monte Carlo SIR: users uniform in centre hexagon (R=1), 6 first-tier co-channel BSs
def hex_points(m):
    pts = []
    while len(pts) < m:
        x, y = rng.uniform(-1, 1, 2)
        if abs(y) <= np.sqrt(3)/2 and abs(y) <= np.sqrt(3)*(1 - abs(x)):  # flat-top hexagon, circumradius 1
            pts.append((x, y))
    return np.array(pts)

def sir_samples(N, n=4, m=20000):
    D = np.sqrt(3*N)
    ang = np.arange(6)*np.pi/3 + np.pi/6
    bs = np.stack([D*np.cos(ang), D*np.sin(ang)], 1)
    u = hex_points(m)
    ds = np.linalg.norm(u, axis=1)
    di = np.linalg.norm(u[:, None, :] - bs[None], axis=2)
    return 10*np.log10(ds**(-n)/np.sum(di**(-n), 1))

plt.figure(figsize=(7.5, 4))
for N in [3, 4, 7, 12]:
    s = np.sort(sir_samples(N)); p = np.arange(1, s.size+1)/s.size
    plt.plot(s, p, label=f"N = {N} (median {np.median(s):.1f} dB)")
plt.axvline(18, color="k", ls="--", lw=1)
plt.xlabel("SIR (dB)"); plt.ylabel("CDF"); plt.title("Downlink SIR, users uniform in cell, n = 4")
plt.grid(alpha=0.3); plt.legend(fontsize=8); plt.xlim(0, 60); plt.tight_layout(); plt.savefig("lab06_sircdf.png", dpi=150)
s7 = sir_samples(7)
print(f"N=7: P[SIR < 18 dB] = {np.mean(s7 < 18):.3f}, worst-case 1st-percentile SIR = {np.percentile(s7, 1):.1f} dB")

# Erlang B
def erlang_b(A, C):
    B = 1.0
    for k in range(1, C+1):
        B = A*B/(k + A*B)
    return B

def traffic_for_gos(C, gos):
    return brentq(lambda A: erlang_b(A, C) - gos, 1e-6, 10*C + 10)

A = np.logspace(-1, 2, 300)
plt.figure(figsize=(7.5, 4))
for C in [10, 20, 50]:
    plt.loglog(A, [erlang_b(a, C) for a in A], label=f"C = {C}")
plt.axhline(0.02, color="k", ls="--", lw=1)
plt.ylim(1e-4, 1); plt.xlabel("Offered traffic A (Erlang)"); plt.ylabel("Blocking probability")
plt.title("Erlang B"); plt.grid(True, which="both", alpha=0.3); plt.legend(); plt.tight_layout(); plt.savefig("lab06_erlangb.png", dpi=150)

C = 395//7; Acell = traffic_for_gos(C, 0.02)
print(f"Channels/cell = {C}; A(2% GoS) = {Acell:.2f} Erl; users/cell = {Acell/0.03:.0f}; users per 7-cell cluster = {7*Acell/0.03:.0f}")

# Sectoring
for name, i0, sectors in [("omni", 6, 1), ("120 deg", 2, 3), ("60 deg", 1, 6)]:
    sir = 10*np.log10(np.sqrt(21)**4/i0)
    cs = C//sectors; A_s = sectors*traffic_for_gos(cs, 0.02)
    print(f"{name:8s}: SIR = {sir:5.2f} dB, {cs} ch/sector, carried traffic/cell = {A_s:6.2f} Erl, trunking eff. = {A_s/C:.3f} Erl/ch")
