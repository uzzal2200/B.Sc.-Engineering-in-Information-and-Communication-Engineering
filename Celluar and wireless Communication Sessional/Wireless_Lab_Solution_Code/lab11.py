# Lab 11 - Spreading codes and DS-CDMA multiple-access interference
import numpy as np
import matplotlib.pyplot as plt
from scipy.linalg import hadamard
from scipy.stats import norm

rng = np.random.default_rng(11)

def mseq(taps, n):
    """Fibonacci LFSR; taps = feedback exponents of the primitive polynomial, e.g. [5, 2] for x^5+x^2+1."""
    reg = [1]*n; out = []
    for _ in range(2**n - 1):
        out.append(reg[-1]); fb = 0
        for t in taps: fb ^= reg[t-1]
        reg = [fb] + reg[:-1]
    return 1 - 2*np.array(out)           # 0/1 -> +1/-1

def pcorr(a, b):                          # periodic correlation
    return np.array([np.dot(a, np.roll(b, k)) for k in range(len(a))])

m31 = mseq([5, 2], 5); m63 = mseq([6, 1], 6)
u = mseq([5, 2], 5); v = mseq([5, 4, 3, 2], 5)         # preferred pair for n = 5
gold = [u*v] + [u*np.roll(v, k) for k in range(1, 31)] + [u, v]
ac31 = pcorr(m31, m31); ac63 = pcorr(m63, m63)
cc_m = pcorr(u, v); cc_g = pcorr(gold[3], gold[10])
print("m31 autocorr off-peak values:", sorted(set(ac31[1:]))); print("m63 autocorr off-peak:", sorted(set(ac63[1:])))
print("Gold-31 crosscorr values:", sorted(set(cc_g)), "(theory {-1, -9, 7})")
fig, ax = plt.subplots(1, 3, figsize=(10, 3))
ax[0].stem(ac31); ax[0].set_title("m-sequence N=31: autocorrelation")
ax[1].stem(ac63); ax[1].set_title("m-sequence N=63: autocorrelation")
ax[2].stem(cc_g); ax[2].set_title("Gold N=31: cross-correlation")
for a in ax: a.set_xlabel("Shift (chips)")
plt.tight_layout(); plt.savefig("lab11_corr.png", dpi=150)

# ---------- DS-CDMA BER vs number of users at Eb/N0 = 10 dB ----------
EbN0 = 10.0; g = 10**(EbN0/10); Nbits = 20_000
def cdma_ber(codes, K, async_=False, strong=None, blocks=60, Nblk=500):
    """Average over many random delay / code-assignment realisations (one per block)."""
    N = codes.shape[1]; sigma = np.sqrt(N/(2*g))          # chip amplitude 1 -> Eb = N
    errs = 0; tot = 0
    for _ in range(blocks):
        idx = rng.permutation(len(codes))[:K]                # random code assignment
        bits = 2*rng.integers(0, 2, (K, Nblk + 2)) - 1.0
        amps = np.ones(K)
        if strong is not None: amps[1:1+strong] = np.sqrt(10)   # interferer 10 dB stronger (near-far)
        rx = np.zeros((Nblk + 2)*N)
        for k in range(K):
            x = amps[k]*np.kron(bits[k], codes[idx[k]])
            tau = 0 if (k == 0 or not async_) else rng.integers(0, N)
            rx += np.roll(x, tau)
        rx += sigma*rng.standard_normal(rx.size)
        y = rx.reshape(-1, N) @ codes[idx[0]]
        errs += np.sum((y[1:-1] > 0) != (bits[0, 1:-1] > 0)); tot += Nblk
    return errs/tot

W = hadamard(16)[1:]                                     # skip all-ones row
G = np.array(gold[:31])
Ks = [1, 2, 4, 6, 8, 10, 12, 15]
ber_w = [cdma_ber(W, K) for K in Ks]
ber_g = [cdma_ber(G, K, async_=True) for K in Ks]
# Standard Gaussian approximation. Integer (chip-aligned) random delays -> MAI variance (K-1)/N;
# with continuous random delays and rectangular chips it would be (K-1)/(3N).
ber_ga = [norm.sf(1/np.sqrt((K-1)/31 + 1/(2*g))) for K in Ks]
ber_ga3 = [norm.sf(1/np.sqrt((K-1)/(3*31) + 1/(2*g))) for K in Ks]
ber_nf = [cdma_ber(G, K, async_=True, strong=1) if K > 1 else ber_g[0] for K in Ks]
ber_pc = ber_g  # ideal power control = all users received at equal power
print("K   Walsh16-sync  Gold31-async  SGA (K-1)/N  SGA (K-1)/3N  near-far(1 strong)")
for i, K in enumerate(Ks):
    print(f"{K:2d}  {ber_w[i]:.2e}      {ber_g[i]:.2e}      {ber_ga[i]:.2e}     {ber_ga3[i]:.2e}      {ber_nf[i]:.2e}")
plt.figure(figsize=(7.5, 4.2))
plt.semilogy(Ks, np.maximum(ber_w, 1e-6), "o-", label="Walsh-16, synchronous")
plt.semilogy(Ks, ber_g, "s-", label="Gold-31, asynchronous (sim)")
plt.semilogy(Ks, ber_ga, "k--", label="Gaussian approx., var = (K-1)/N")
plt.semilogy(Ks, ber_ga3, "k:", label="Gaussian approx., var = (K-1)/3N")
plt.semilogy(Ks, ber_nf, "^-", label="Gold-31 async, one interferer +10 dB")
plt.axhline(norm.sf(np.sqrt(2*g)), color="gray", ls=":", label="Single user (AWGN)")
plt.xlabel("Number of users K"); plt.ylabel("BER of user 1"); plt.title("DS-CDMA at Eb/N0 = 10 dB")
plt.grid(True, which="both", alpha=0.3); plt.legend(fontsize=8); plt.tight_layout(); plt.savefig("lab11_cdma.png", dpi=150)

# Capacity comparison in 1.25 MHz (one-way), classic textbook assumptions
fdma = 1.25e6/30e3/7
tdma = 1.25e6/30e3*3/7
WR = 1.2288e6/9600; EbI0 = 10**(7/10); v = 0.4; f_oth = 0.55
cdma_users = 1 + WR/EbI0/(1 + f_oth)/v
print(f"Channels per cell in 1.25 MHz: FDMA(AMPS, N=7) = {fdma:.1f}, TDMA(IS-136, N=7) = {tdma:.1f}, CDMA(IS-95) ~ {cdma_users:.0f} (x3 with sectoring)")
