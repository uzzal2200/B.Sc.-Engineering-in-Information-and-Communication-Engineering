# Lab 14 - Baseband OFDM link: cyclic prefix, one-tap equalization, subcarrier fading
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(14)
N = 64; L = 6                                         # subcarriers, channel taps
pdp = np.exp(-np.arange(L)/3.0); pdp /= pdp.sum()      # exponential power-delay profile

def qam_map(bits, M):
    k = int(np.log2(M)); m = int(np.sqrt(M))
    b = bits.reshape(-1, k)
    def gray_pam(bb):
        v = np.zeros(bb.shape[0], int)
        for j in range(bb.shape[1]): v = (v << 1) | bb[:, j]
        g = v ^ (v >> 1)        # inverse Gray: find level index whose Gray code is v
        lvl = np.zeros_like(v)
        for i in range(m): lvl[(i ^ (i >> 1)) == v] = i
        return 2*lvl - (m - 1)
    I = gray_pam(b[:, :k//2]); Q = gray_pam(b[:, k//2:])
    return (I + 1j*Q)/np.sqrt(2*(M - 1)/3)

def qam_demap(sym, M):
    k = int(np.log2(M)); m = int(np.sqrt(M)); s = sym*np.sqrt(2*(M - 1)/3)
    def pam_bits(x):
        lvl = np.clip(np.round((x + (m - 1))/2), 0, m - 1).astype(int); g = lvl ^ (lvl >> 1)
        return np.array([(g >> (k//2 - 1 - j)) & 1 for j in range(k//2)]).T
    return np.hstack([pam_bits(s.real), pam_bits(s.imag)]).ravel()

def ofdm_ber(EbN0_dB, M=4, Ncp=16, nsym=300, rep=False, return_syms=False):
    k = int(np.log2(M)); Nd = N//2 if rep else N
    bits = rng.integers(0, 2, nsym*Nd*k)
    X = qam_map(bits, M).reshape(nsym, Nd)
    if rep: X = np.hstack([X, X])                      # same symbol on subcarriers k and k+32
    x = np.fft.ifft(X, axis=1)*np.sqrt(N)
    xcp = np.hstack([x[:, N - Ncp:], x]) if Ncp else x
    tx = xcp.ravel()
    h = np.sqrt(pdp/2)*(rng.standard_normal(L) + 1j*rng.standard_normal(L))   # one channel per run (block fading)
    rx = np.convolve(tx, h)[:tx.size]
    EsN0 = 10**(EbN0_dB/10)*k*(0.5 if rep else 1)*N/(N + Ncp)   # energy per transmitted subcarrier symbol
    rx += np.sqrt(1/(2*EsN0))*(rng.standard_normal(rx.size) + 1j*rng.standard_normal(rx.size))
    Y = np.fft.fft(rx.reshape(nsym, N + Ncp)[:, Ncp:], axis=1)/np.sqrt(N)
    H = np.fft.fft(h, N)
    if rep:
        Hc = np.vstack([H[:Nd], H[Nd:]]); Yc = np.stack([Y[:, :Nd], Y[:, Nd:]])
        Z = np.sum(np.conj(Hc)[:, None, :]*Yc, 0)/np.sum(np.abs(Hc)**2, 0)   # MRC of the two copies
    else:
        Z = Y/H
    bh = qam_demap(Z.ravel(), M)
    if return_syms: return Y, Z, H
    return np.mean(bh != bits)

def avg_ber(EbN0, runs=300, **kw): return np.mean([ofdm_ber(EbN0, **kw) for _ in range(runs)])

EbN0 = np.arange(0, 31, 3)
g = 10**(EbN0/10)
plt.figure(figsize=(8, 4.8))
for Ncp, mk in [(0, "x"), (4, "v"), (8, "o"), (16, "s")]:
    b = [avg_ber(e, Ncp=Ncp) for e in EbN0]
    plt.semilogy(EbN0, b, mk + "-", ms=5, label=f"QPSK, CP = {Ncp}")
    print(f"QPSK CP={Ncp:2d}: " + " ".join(f"{x:.1e}" for x in b))
b16 = [avg_ber(e, M=16, Ncp=16) for e in EbN0]; plt.semilogy(EbN0, b16, "d-", ms=5, label="16-QAM, CP = 16")
print("16QAM CP=16: " + " ".join(f"{x:.1e}" for x in b16))
brep = [avg_ber(e, Ncp=16, rep=True) for e in EbN0]; plt.semilogy(EbN0, brep, "^-", ms=5, label="QPSK, CP = 16, repetition + freq. interleaving")
print("QPSK rep    : " + " ".join(f"{x:.1e}" for x in brep))
plt.semilogy(EbN0, 0.5*(1 - np.sqrt(g/(1 + g))), "k--", label="QPSK Rayleigh theory")
plt.ylim(1e-5, 0.6); plt.xlabel("Eb/N0 (dB)"); plt.ylabel("BER"); plt.title("OFDM, N = 64, 6-tap multipath channel")
plt.grid(True, which="both", alpha=0.3); plt.legend(fontsize=7); plt.tight_layout(); plt.savefig("lab14_ber.png", dpi=150)

# Constellations and subcarrier gains
Y, Z, H = ofdm_ber(25, M=16, Ncp=16, nsym=200, return_syms=True)
fig, ax = plt.subplots(1, 3, figsize=(11, 3.4))
ax[0].plot(Y.real.ravel(), Y.imag.ravel(), ".", ms=1); ax[0].set_title("Received (before EQ)")
ax[1].plot(Z.real.ravel(), Z.imag.ravel(), ".", ms=1); ax[1].set_title("After one-tap EQ (16-QAM, 25 dB)")
for a in ax[:2]: a.set_aspect("equal"); a.set_xlim(-2, 2); a.set_ylim(-2, 2)
ax[2].stem(np.arange(N), 20*np.log10(np.abs(H)), bottom=-30); ax[2].set_xlabel("Subcarrier k"); ax[2].set_ylabel("|H(k)| (dB)")
ax[2].set_title("Subcarrier gains"); plt.tight_layout(); plt.savefig("lab14_const.png", dpi=150)

for Ncp in [4, 8, 16]: print(f"CP={Ncp}: efficiency N/(N+Ncp) = {N/(N+Ncp):.3f}, SNR loss = {10*np.log10((N+Ncp)/N):.2f} dB")
