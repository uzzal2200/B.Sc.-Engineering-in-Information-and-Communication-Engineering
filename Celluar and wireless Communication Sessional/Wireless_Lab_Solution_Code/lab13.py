# Lab 13 - Multiuser capacity regions, uplink/downlink duality, MIMO capacity, opportunistic scheduling
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(13)
g1, g2 = 10**(10/10), 10**(5/10)        # SNR of user 1 and user 2 (power P = 1, unit noise)
C = lambda x: np.log2(1 + x)

# ---- Uplink (MAC) capacity region ----
C1, C2, Cs = C(g1), C(g2), C(g1 + g2)
print(f"MAC: C1 = {C1:.3f}, C2 = {C2:.3f}, sum = {Cs:.3f} b/s/Hz")
print(f"SIC corner A (decode 2 first): R1 = {C1:.3f}, R2 = {Cs - C1:.3f}")
print(f"SIC corner B (decode 1 first): R1 = {Cs - C2:.3f}, R2 = {C2:.3f}")
al = np.linspace(0, 1, 200)
R_tdma = (al*C1, (1 - al)*C2)
R_fdma = (al*C(g1/np.maximum(al, 1e-9)), (1 - al)*C(g2/np.maximum(1 - al, 1e-9)))
i = np.argmax(R_fdma[0] + R_fdma[1]); print(f"FDMA best sum rate {R_fdma[0][i] + R_fdma[1][i]:.3f} at alpha = {al[i]:.2f} (= g1/(g1+g2) = {g1/(g1+g2):.2f})")

# ---- Downlink (BC) superposition coding, total power P = 1 ----
be = np.linspace(0, 1, 200)              # fraction of power to the strong user 1
R1_bc = C(be*g1); R2_bc = C((1 - be)*g2/(be*g2 + 1))
R_ts = (al*C1, (1 - al)*C2)

# ---- Duality: BC region = union of dual-MAC regions with P1 + P2 = 1 ----
dual_pts = []
for p1 in np.linspace(0, 1, 400):
    p2 = 1 - p1
    dual_pts += [(C(p1*g1), C(p1*g1 + p2*g2) - C(p1*g1)), (C(p1*g1 + p2*g2) - C(p2*g2), C(p2*g2))]
dual_pts = np.array(dual_pts)
err = max(abs(np.interp(r1, R1_bc, R2_bc) - np.max(dual_pts[np.abs(dual_pts[:, 0] - r1) < 0.01, 1], initial=0))
          for r1 in np.linspace(0.1, C1 - 0.1, 30))
print(f"Max gap between BC boundary and union of dual MAC regions: {err:.3f} b/s/Hz")

fig, ax = plt.subplots(1, 2, figsize=(10, 4))
ax[0].plot([0, C1, Cs - C2, 0], [C2, C2, C2, C2], alpha=0)       # dummy for limits
ax[0].fill([0, C1, C1, Cs - C2, 0], [0, 0, Cs - C1, C2, C2], alpha=0.2, label="MAC capacity region")
ax[0].plot(*R_tdma, "--", label="TDMA (time sharing)"); ax[0].plot(*R_fdma, ":", lw=2, label="FDMA (power concentrated)")
ax[0].plot([C1, Cs - C2], [Cs - C1, C2], "ko"); ax[0].annotate("SIC corners", (Cs - C2, C2), (1.2, 2.2), arrowprops=dict(arrowstyle="->"))
ax[0].set_xlabel("R1 (b/s/Hz)"); ax[0].set_ylabel("R2 (b/s/Hz)"); ax[0].set_title("Uplink: SNR1 = 10 dB, SNR2 = 5 dB"); ax[0].legend(fontsize=7)
ax[1].plot(R1_bc, R2_bc, label="Superposition coding (BC capacity)")
ax[1].plot(*R_ts, "--", label="Time sharing")
ax[1].plot(dual_pts[::7, 0], dual_pts[::7, 1], ".", ms=2, color="gray", label="Dual-MAC points (P1+P2=P)")
ax[1].set_xlabel("R1 (b/s/Hz)"); ax[1].set_ylabel("R2 (b/s/Hz)"); ax[1].set_title("Downlink and uplink-downlink duality"); ax[1].legend(fontsize=7)
for a in ax: a.grid(alpha=0.3); a.set_xlim(0, 4); a.set_ylim(0, 2.6)
plt.tight_layout(); plt.savefig("lab13_regions.png", dpi=150)

# ---- Ergodic MIMO capacity (i.i.d. Rayleigh, equal power, no CSIT) ----
snr_dB = np.arange(0, 31, 5); trials = 2000
plt.figure(figsize=(7.5, 4.2))
print("SNR(dB) " + " ".join(f"{n}x{n:<4d}" for n in [1, 2, 4, 8]))
caps = {}
for n in [1, 2, 4, 8]:
    caps[n] = []
    for s in snr_dB:
        rho = 10**(s/10); acc = 0
        H = (rng.standard_normal((trials, n, n)) + 1j*rng.standard_normal((trials, n, n)))/np.sqrt(2)
        M = np.eye(n) + rho/n*H @ np.conj(np.transpose(H, (0, 2, 1)))
        caps[n].append(np.mean(np.log2(np.real(np.linalg.det(M)))))
    plt.plot(snr_dB, caps[n], "o-", label=f"{n} x {n}")
for i, s in enumerate(snr_dB):
    print(f"{s:6d}  " + " ".join(f"{caps[n][i]:7.2f}" for n in [1, 2, 4, 8]))
print("Slope 20->30 dB (b/s/Hz per 3 dB):", {n: round((caps[n][-1] - caps[n][-3])/(10/3.0103), 2) for n in caps})
plt.xlabel("SNR (dB)"); plt.ylabel("Ergodic capacity (b/s/Hz)"); plt.title("MIMO capacity, i.i.d. Rayleigh")
plt.grid(alpha=0.3); plt.legend(); plt.tight_layout(); plt.savefig("lab13_mimo.png", dpi=150)

# ---- Opportunistic (max-SNR) vs round-robin scheduling ----
Ks = [1, 2, 4, 8, 16, 32]; rho = 10.0; T = 20000
rr, mx = [], []
for K in Ks:
    gains = rng.exponential(1, (T, K))
    rr.append(np.mean(C(rho*gains[:, 0]))); mx.append(np.mean(C(rho*gains.max(1))))
print("K  round-robin  max-SNR  (b/s/Hz)"); [print(f"{K:2d}  {a:8.3f}  {b:8.3f}") for K, a, b in zip(Ks, rr, mx)]
plt.figure(figsize=(6.5, 3.6))
plt.semilogx(Ks, rr, "s-", label="Round robin"); plt.semilogx(Ks, mx, "o-", label="Max-SNR (opportunistic)")
plt.xticks(Ks, Ks); plt.xlabel("Number of users K"); plt.ylabel("Sum throughput (b/s/Hz)")
plt.title("Multiuser diversity, average SNR 10 dB"); plt.grid(alpha=0.3); plt.legend(); plt.tight_layout(); plt.savefig("lab13_sched.png", dpi=150)
