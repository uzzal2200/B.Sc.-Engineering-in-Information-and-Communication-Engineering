# Lab 8 - Receiver diversity (SC, threshold/SSC, MRC, EGC) and Alamouti 2x1
import numpy as np
import matplotlib.pyplot as plt
from scipy.special import comb

rng = np.random.default_rng(8)
Nb = 1_000_000
EbN0_dB = np.arange(0, 21, 2)

def cn(*shape): return (rng.standard_normal(shape) + 1j*rng.standard_normal(shape))/np.sqrt(2)

def ber_mrc_theory(g, M):
    mu = np.sqrt(g/(1 + g))
    return ((1 - mu)/2)**M * sum(comb(M - 1 + k, k)*((1 + mu)/2)**k for k in range(M))

res = {k: [] for k in ["SC2", "SC4", "SSC2", "MRC1", "MRC2", "MRC4", "EGC2", "EGC4", "ALA"]}
for e in EbN0_dB:
    g = 10**(e/10); N0 = 1/g
    b = rng.integers(0, 2, Nb); s = 2*b - 1.0
    for M in [1, 2, 4]:
        h = cn(M, Nb); n = np.sqrt(N0)*cn(M, Nb)
        y = h*s + n
        # MRC
        z = np.sum(np.conj(h)*y, 0).real
        res.setdefault(f"MRC{M}", []);
        if M in (1, 2, 4): res[f"MRC{M}"].append(np.mean((z > 0) != b))
        if M > 1:
            # Selection combining: branch with largest |h|
            i = np.argmax(np.abs(h), 0); hs = h[i, np.arange(Nb)]; ys = y[i, np.arange(Nb)]
            res[f"SC{M}"].append(np.mean(((np.conj(hs)*ys).real > 0) != b))
            # EGC: co-phase and add with unit gains
            z = np.sum(np.exp(-1j*np.angle(h))*y, 0).real
            res[f"EGC{M}"].append(np.mean((z > 0) != b))
        if M == 2:
            # Switch-and-stay (threshold) combining, threshold = average SNR (gamma_T = g)
            gT = g; cur = 0; dec = np.empty(Nb, bool)
            snr = np.abs(h)**2*g
            # vectorised approximation of SSC: stay on branch 0 unless below threshold, then switch
            state = np.zeros(Nb, int)
            for k in range(1, Nb):
                state[k] = state[k-1] if snr[state[k-1], k] >= gT else 1 - state[k-1]
            hs = h[state, np.arange(Nb)]; ys = y[state, np.arange(Nb)]
            res["SSC2"].append(np.mean(((np.conj(hs)*ys).real > 0) != b))
    # Alamouti 2x1, total Tx power split equally between the 2 antennas
    b2 = b[: Nb - Nb % 2]; s2 = 2*b2 - 1.0
    s1, s2b = s2[0::2], s2[1::2]; K = s1.size
    h1, h2 = cn(K), cn(K)
    n1, n2 = np.sqrt(N0)*cn(K), np.sqrt(N0)*cn(K)
    r1 = (h1*s1 + h2*s2b)/np.sqrt(2) + n1
    r2 = (-h1*np.conj(s2b) + h2*np.conj(s1))/np.sqrt(2) + n2
    e1 = np.conj(h1)*r1 + h2*np.conj(r2)
    e2 = np.conj(h2)*r1 - h1*np.conj(r2)
    est = np.empty(b2.size); est[0::2] = e1.real; est[1::2] = e2.real
    res["ALA"].append(np.mean((est > 0) != b2))

g = 10**(EbN0_dB/10)
plt.figure(figsize=(8, 5))
for M, mk in [(1, "o"), (2, "s"), (4, "^")]:
    plt.semilogy(EbN0_dB, ber_mrc_theory(g, M), "k-", lw=0.8)
    plt.semilogy(EbN0_dB, res[f"MRC{M}"], mk, label=f"MRC M={M} (sim)" if M > 1 else "No diversity (sim)")
for k, st in [("SC2", "s--"), ("SC4", "^--"), ("EGC2", "s:"), ("EGC4", "^:"), ("SSC2", "x-."), ("ALA", "d-")]:
    plt.semilogy(EbN0_dB, res[k], st, ms=5, label={"SC2": "SC M=2", "SC4": "SC M=4", "EGC2": "EGC M=2", "EGC4": "EGC M=4",
                                                   "SSC2": "Threshold (SSC) M=2", "ALA": "Alamouti 2x1"}[k])
plt.ylim(1e-6, 0.5); plt.xlabel("Eb/N0 (dB)"); plt.ylabel("BER")
plt.title("BPSK over Rayleigh fading with diversity (black lines: MRC theory)")
plt.grid(True, which="both", alpha=0.3); plt.legend(fontsize=7, ncol=2); plt.tight_layout(); plt.savefig("lab08_diversity.png", dpi=150)

# SC outage probability
G = np.logspace(-0.5, 3, 200); g0 = 1.0
plt.figure(figsize=(7, 3.8))
for M in [1, 2, 3, 4]:
    plt.loglog(10*np.log10(G), (1 - np.exp(-g0/G))**M, label=f"M = {M}")
plt.xscale("linear"); plt.ylim(1e-6, 1); plt.xlabel("Average branch SNR $\\Gamma$ (dB)"); plt.ylabel("Outage probability")
plt.title("Selection combining outage, threshold $\\gamma_0$ = 0 dB"); plt.grid(True, which="both", alpha=0.3); plt.legend()
plt.tight_layout(); plt.savefig("lab08_outage.png", dpi=150)

print("Eb/N0  " + "  ".join(f"{k:>8s}" for k in res))
for i, e in enumerate(EbN0_dB):
    print(f"{e:5d}  " + "  ".join(f"{res[k][i]:8.1e}" for k in res))
# diversity order from slope between 14 and 20 dB
for k in ["MRC1", "MRC2", "MRC4", "SC2", "ALA"]:
    i1, i2 = list(EbN0_dB).index(10), list(EbN0_dB).index(16 if k == "MRC4" else 20)
    if res[k][i2] > 0:
        print(f"{k}: slope-based diversity order = {-(np.log10(res[k][i2]) - np.log10(res[k][i1]))/((EbN0_dB[i2]-EbN0_dB[i1])/10):.2f}")
