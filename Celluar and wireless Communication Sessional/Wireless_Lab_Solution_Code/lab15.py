# Lab 15 - PAPR, clipping, CFO/ICI, SC-FDMA, 2x2 MIMO-OFDM and MC-CDMA
import numpy as np
import matplotlib.pyplot as plt
from scipy.linalg import hadamard

rng = np.random.default_rng(15)
def qpsk(n): return ((2*rng.integers(0, 2, n) - 1) + 1j*(2*rng.integers(0, 2, n) - 1))/np.sqrt(2)
def cn(*s): return (rng.standard_normal(s) + 1j*rng.standard_normal(s))/np.sqrt(2)
def papr_dB(x): return 10*np.log10(np.max(np.abs(x)**2, 1)/np.mean(np.abs(x)**2, 1))
def ccdf(p, th): return np.array([np.mean(p > t) for t in th])
OS = 4; th = np.linspace(2, 13, 100); nsym = 10000

# ---- 1. PAPR CCDF and clipping ----
fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
for N in [64, 256, 1024]:
    X = qpsk(nsym*N).reshape(nsym, N)
    Xo = np.hstack([X[:, :N//2], np.zeros((nsym, (OS - 1)*N)), X[:, N//2:]])   # 4x oversampling
    p = papr_dB(np.fft.ifft(Xo, axis=1))
    ax[0].semilogy(th, ccdf(p, th), label=f"OFDM N = {N}")
    print(f"N={N}: PAPR exceeded with prob 1e-3 = {np.percentile(p, 99.9):.2f} dB")
# SC-FDMA vs OFDMA (M = 64 data symbols in N = 256)
N, M = 256, 64
d = qpsk(nsym*M).reshape(nsym, M)
for name, F in [("OFDMA (64 of 256 subc.)", d), ("SC-FDMA localized (DFT-spread)", np.fft.fft(d, axis=1)/np.sqrt(M))]:
    X = np.zeros((nsym, N*OS), complex); X[:, :M] = F
    p = papr_dB(np.fft.ifft(X, axis=1)); ax[0].semilogy(th, ccdf(p, th), "--", label=name)
    print(f"{name}: 99.9% PAPR = {np.percentile(p, 99.9):.2f} dB")
ax[0].set_ylim(1e-4, 1); ax[0].set_xlabel("PAPR0 (dB)"); ax[0].set_ylabel("P(PAPR > PAPR0)")
ax[0].set_title("PAPR CCDF (QPSK, 4x oversampling)"); ax[0].grid(True, which="both", alpha=0.3); ax[0].legend(fontsize=7)

# Clipping: N = 256, clip ratio CR = A/rms; AWGN; BER vs Eb/N0
N = 256; EbN0 = np.arange(0, 13, 2)
for CR in [None, 1.4, 1.0, 0.8]:
    ber = []
    for e in EbN0:
        bI = rng.integers(0, 2, (2000, N)); bQ = rng.integers(0, 2, (2000, N))
        X = ((2*bI - 1) + 1j*(2*bQ - 1))/np.sqrt(2)
        x = np.fft.ifft(X, axis=1)*np.sqrt(N)
        if CR:
            A = CR*np.sqrt(np.mean(np.abs(x)**2)); m = np.abs(x) > A; x[m] = A*x[m]/np.abs(x[m])
        N0 = 1/(2*10**(e/10))
        y = x + np.sqrt(N0/2)*(rng.standard_normal(x.shape) + 1j*rng.standard_normal(x.shape))
        Y = np.fft.fft(y, axis=1)/np.sqrt(N)
        ber.append((np.mean((Y.real > 0) != bI) + np.mean((Y.imag > 0) != bQ))/2)
    ax[1].semilogy(EbN0, np.maximum(ber, 1e-6), "o-", ms=4, label="No clipping" if CR is None else f"CR = {CR}")
    print(f"Clip CR={CR}: BER@10 dB = {ber[5]:.2e}")
ax[1].set_xlabel("Eb/N0 (dB)"); ax[1].set_ylabel("BER"); ax[1].set_title("Effect of clipping (QPSK, N = 256, AWGN)")
ax[1].grid(True, which="both", alpha=0.3); ax[1].legend(fontsize=8)
plt.tight_layout(); plt.savefig("lab15_papr.png", dpi=150)

# ---- 2. CFO and ICI ----
N = 64; fig, ax = plt.subplots(1, 4, figsize=(11, 2.9))
print("eps   SIR(ICI) sim  theory-approx")
for i, eps in enumerate([0.0, 0.05, 0.1, 0.2]):
    X = qpsk(500*N).reshape(500, N); x = np.fft.ifft(X, axis=1)
    n = np.arange(N); y = x*np.exp(2j*np.pi*eps*n/N); Y = np.fft.fft(y, axis=1)
    c0 = np.sum(np.exp(2j*np.pi*eps*n/N))/N; Z = Y/c0               # remove common phase rotation + attenuation
    sir = 10*np.log10(1/np.mean(np.abs(Z - X)**2)) if eps else np.inf
    approx = 10*np.log10(3/(np.pi*eps)**2) if eps else np.inf
    print(f"{eps:4.2f}  {sir:8.2f}     {approx:8.2f}")
    ax[i].plot(Z.real.ravel(), Z.imag.ravel(), ".", ms=1); ax[i].set_title(f"CFO = {eps} x subc. spacing", fontsize=9)
    ax[i].set_aspect("equal"); ax[i].set_xlim(-1.3, 1.3); ax[i].set_ylim(-1.3, 1.3)
plt.tight_layout(); plt.savefig("lab15_cfo.png", dpi=150)

# ---- 3. 2x2 MIMO-OFDM (ZF spatial multiplexing, Alamouti) vs SISO, Rayleigh per subcarrier ----
EbN0 = np.arange(0, 31, 3); Ns = 200_000
res = {"SISO": [], "2x2 ZF (spatial mux.)": [], "2x2 Alamouti": [], "MC-CDMA L=8, full load, MMSE": [], "MC-CDMA L=8, full load, EGC": []}
for e in EbN0:
    g = 10**(e/10)                                      # Eb/N0 per bit, QPSK -> Es/N0 = 2g
    N0 = 1/(2*g)
    s = qpsk(Ns); bI, bQ = s.real > 0, s.imag > 0
    def err(z): return (np.mean((z.real > 0) != bI) + np.mean((z.imag > 0) != bQ))/2
    h = cn(Ns); res["SISO"].append(err((h*s + np.sqrt(N0)*cn(Ns))/h))
    # ZF: 2 streams, each antenna power 1/2 -> per-stream Es = 1/2, but 2 symbols per channel use
    s2 = s.reshape(-1, 2).T; H = cn(Ns//2, 2, 2)
    y = np.einsum("kij,jk->ik", H, s2/np.sqrt(2)) + np.sqrt(N0/2)*cn(2, Ns//2)   # per-bit energy kept equal
    z = np.einsum("kij,jk->ik", np.linalg.inv(H), y)*np.sqrt(2)
    res["2x2 ZF (spatial mux.)"].append(err(z.T.ravel()))
    # Alamouti 2x2, 1 symbol per channel use
    s1, s2_ = s[0::2], s[1::2]; K = s1.size; Hh = cn(K, 2, 2)
    n1, n2 = np.sqrt(N0)*cn(2, K), np.sqrt(N0)*cn(2, K)
    r1 = (Hh[:, :, 0].T*s1 + Hh[:, :, 1].T*s2_)/np.sqrt(2) + n1
    r2 = (-Hh[:, :, 0].T*np.conj(s2_) + Hh[:, :, 1].T*np.conj(s1))/np.sqrt(2) + n2
    e1 = np.sum(np.conj(Hh[:, :, 0].T)*r1 + Hh[:, :, 1].T*np.conj(r2), 0)
    e2 = np.sum(np.conj(Hh[:, :, 1].T)*r1 - Hh[:, :, 0].T*np.conj(r2), 0)
    z = np.empty(Ns, complex); z[0::2] = e1; z[1::2] = e2; res["2x2 Alamouti"].append(err(z))
    # MC-CDMA: 8 users spread with Walsh-8 over 8 independently faded subcarriers
    Lsp = 8; W = hadamard(Lsp)/np.sqrt(Lsp); S = s.reshape(-1, Lsp)          # rows: blocks, cols: users
    Hd = cn(S.shape[0], Lsp)
    Y = Hd*(S @ W.T) + np.sqrt(N0)*cn(S.shape[0], Lsp)
    for nm, G_ in [("MMSE", np.conj(Hd)/(np.abs(Hd)**2 + N0)), ("EGC", np.conj(Hd)/np.abs(Hd))]:
        Zc = (G_*Y) @ W
        if nm == "EGC": Zc = Zc/np.mean(np.abs(Hd), 1, keepdims=True)
        res[f"MC-CDMA L=8, full load, {nm}"].append(err(Zc.ravel()))
plt.figure(figsize=(8, 4.6))
for (k, v), mk in zip(res.items(), ["o-", "s-", "^-", "d-", "x--"]):
    plt.semilogy(EbN0, np.maximum(v, 1e-6), mk, ms=5, label=k)
plt.ylim(1e-5, 0.5); plt.xlabel("Eb/N0 (dB)"); plt.ylabel("BER"); plt.title("Per-subcarrier BER, QPSK, flat Rayleigh per subcarrier")
plt.grid(True, which="both", alpha=0.3); plt.legend(fontsize=8); plt.tight_layout(); plt.savefig("lab15_mimo_mccdma.png", dpi=150)
print("Eb/N0  " + " | ".join(res))
for i, e in enumerate(EbN0):
    print(f"{e:4d}  " + "  ".join(f"{res[k][i]:.1e}" for k in res))
