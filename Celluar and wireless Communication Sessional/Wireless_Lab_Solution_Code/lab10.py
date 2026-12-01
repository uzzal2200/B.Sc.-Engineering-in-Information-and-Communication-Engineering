# Lab 10 - DFE, MLSE (Viterbi) and adaptive LMS / RLS equalization
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm

rng = np.random.default_rng(10)
h = np.array([0.407, 0.815, 0.407])

def channel(s, N0):
    return np.convolve(s, h)[:s.size] + np.sqrt(N0/2)*rng.standard_normal(s.size)

# ---------- MMSE-DFE: Wiener solution estimated from a long training block ----------
Nf, Nb_, d = 7, 2, 3
def dfe_design(N0, Ntr=50_000):
    s = 2*rng.integers(0, 2, Ntr) - 1.0; r = channel(s, N0)
    X, y = [], []
    for n in range(Nf + Nb_ + d, Ntr):
        X.append(np.r_[r[n-Nf+1:n+1][::-1], s[n-d-Nb_:n-d][::-1]]); y.append(s[n-d])
    X, y = np.array(X), np.array(y)
    return np.linalg.solve(X.T @ X, X.T @ y)

def dfe_run(w, N0, Nb=200_000, genie=False):
    s = 2*rng.integers(0, 2, Nb) - 1.0; r = channel(s, N0)
    dec = np.zeros(Nb); err = 0; cnt = 0
    for n in range(Nf + Nb_ + d, Nb):
        past = s[n-d-Nb_:n-d][::-1] if genie else dec[n-d-Nb_:n-d][::-1]
        z = w[:Nf] @ r[n-Nf+1:n+1][::-1] + w[Nf:] @ past
        dec[n-d] = 1.0 if z > 0 else -1.0
        err += dec[n-d] != s[n-d]; cnt += 1
    return err/cnt

def mmse_le(N0, L=11, Nb=200_000):
    H = np.zeros((L + 2, L))
    for i in range(L): H[i:i+3, i] = h
    H = H.T; dd = (L + 2)//2; e = np.zeros(L + 2); e[dd] = 1
    w = np.linalg.solve(H @ H.T + N0/2*np.eye(L), H @ e)
    s = 2*rng.integers(0, 2, Nb) - 1.0; z = np.convolve(channel(s, N0), w)[dd:dd+Nb-dd]
    return np.mean((z > 0) != (s[:Nb-dd] > 0))

# ---------- MLSE with the Viterbi algorithm (4 states, BPSK, 3-tap channel) ----------
def viterbi(r):
    states = [(a, b) for a in (-1, 1) for b in (-1, 1)]     # (s[n-1], s[n-2])
    cost = np.zeros(4); paths = [[] for _ in range(4)]
    surv = np.zeros((r.size, 4), int); inp = np.zeros((r.size, 4))
    for n in range(r.size):
        new = np.full(4, np.inf); bp = np.zeros(4, int); bi = np.zeros(4)
        for j, (p1, p2) in enumerate(states):
            for x in (-1, 1):
                k = states.index((x, p1))
                m = cost[j] + (r[n] - (h[0]*x + h[1]*p1 + h[2]*p2))**2
                if m < new[k]: new[k], bp[k], bi[k] = m, j, x
        cost = new; surv[n] = bp; inp[n] = bi
    k = np.argmin(cost); out = np.zeros(r.size)
    for n in range(r.size - 1, -1, -1):
        out[n] = inp[n, k]; k = surv[n, k]
    return out

def mlse_run(N0, Nb=60_000):
    s = 2*rng.integers(0, 2, Nb) - 1.0
    return np.mean(viterbi(channel(s, N0)) != s)

EbN0 = np.arange(0, 19, 2)
ber = {"MMSE-LE (11 taps)": [], "DFE (decision feedback)": [], "DFE (correct past decisions)": [], "MLSE (Viterbi)": []}
for e in EbN0:
    N0 = 10**(-e/10); w = dfe_design(N0)
    ber["MMSE-LE (11 taps)"].append(mmse_le(N0))
    ber["DFE (decision feedback)"].append(dfe_run(w, N0))
    ber["DFE (correct past decisions)"].append(dfe_run(w, N0, genie=True))
    ber["MLSE (Viterbi)"].append(mlse_run(N0))
plt.figure(figsize=(8, 4.6))
plt.semilogy(EbN0, norm.sf(np.sqrt(2*10**(EbN0/10))), "k-", label="AWGN bound")
for (k, v), mk in zip(ber.items(), ["o-", "s-", "s--", "^-"]):
    plt.semilogy(EbN0, np.maximum(v, 1e-6), mk, ms=5, label=k)
plt.ylim(1e-5, 0.5); plt.xlabel("Eb/N0 (dB)"); plt.ylabel("BER"); plt.title("Channel B [0.407 0.815 0.407]: LE vs DFE vs MLSE")
plt.grid(True, which="both", alpha=0.3); plt.legend(fontsize=8); plt.tight_layout(); plt.savefig("lab10_ber.png", dpi=150)
print("Eb/N0 " + " | ".join(ber))
for i, e in enumerate(EbN0):
    print(f"{e:4d}  " + "  ".join(f"{ber[k][i]:.2e}" for k in ber))

# ---------- LMS and RLS learning curves (training then decision-directed) ----------
L = 11; dd = 7; Ntr = 500; Ntot = 1500; runs = 100; N0 = 10**(-2.0)   # Eb/N0 = 20 dB
def adapt(alg, mu=0.01, lam=0.99, delta=0.01):
    mse = np.zeros(Ntot)
    for _ in range(runs):
        s = 2*rng.integers(0, 2, Ntot + L) - 1.0; r = channel(s, N0)
        w = np.zeros(L); P = np.eye(L)/delta
        for n in range(L, Ntot + L):
            x = r[n-L+1:n+1][::-1]; y = w @ x
            dref = s[n-dd] if n - L < Ntr else (1.0 if y > 0 else -1.0)
            e = dref - y; mse[n-L] += (s[n-dd] - y)**2
            if alg == "LMS":
                w = w + mu*e*x
            else:
                k = P @ x/(lam + x @ P @ x); w = w + k*e; P = (P - np.outer(k, x @ P))/lam
    return mse/runs

plt.figure(figsize=(8, 4.2))
for mu in [0.001, 0.01, 0.05]:
    m = adapt("LMS", mu=mu); plt.semilogy(np.convolve(m, np.ones(10)/10, "same"), label=f"LMS, mu = {mu}")
    print(f"LMS mu={mu}: MSE after 500 = {m[480:500].mean():.3f}, final = {m[-100:].mean():.3f}")
m = adapt("RLS"); plt.semilogy(np.convolve(m, np.ones(10)/10, "same"), "k", label="RLS, lambda = 0.99")
print(f"RLS: MSE after 50 = {m[40:60].mean():.3f}, final = {m[-100:].mean():.3f}")
plt.axvline(Ntr, color="gray", ls="--"); plt.text(Ntr + 10, 1.5, "training -> decision-directed", fontsize=8)
plt.xlabel("Iteration n"); plt.ylabel("MSE (ensemble average of 100 runs)"); plt.title("Adaptive equalizer learning curves (11 taps, Eb/N0 = 20 dB)")
plt.grid(True, which="both", alpha=0.3); plt.legend(fontsize=8); plt.tight_layout(); plt.savefig("lab10_learning.png", dpi=150)
