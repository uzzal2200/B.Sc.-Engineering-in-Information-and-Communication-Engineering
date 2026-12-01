# Lab 9 - Zero-forcing and MMSE linear equalizers
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm

rng = np.random.default_rng(9)
hB = np.array([0.407, 0.815, 0.407])
hA = np.array([0.04, -0.05, 0.07, -0.21, -0.5, 0.72, 0.36, 0, 0.21, 0.03, 0.07])

def conv_matrix(h, L):
    """(L+len(h)-1) x L matrix so that conv(h, w) = H @ w."""
    H = np.zeros((L + len(h) - 1, L))
    for i in range(L): H[i:i+len(h), i] = h
    return H

def design(h, L, N0=None):
    H = conv_matrix(h, L).T                   # rows: equalizer taps; overall response = w @ H
    d = (L + len(h) - 1)//2                   # decision delay (centre)
    e = np.zeros(H.shape[1]); e[d] = 1
    if N0 is None:                            # ZF (least-squares inverse)
        w = np.linalg.lstsq(H.T, e, rcond=None)[0]
    else:                                     # MMSE (unit-power symbols)
        w = np.linalg.solve(H @ H.T + N0*np.eye(L), H @ e)
    return w, d

def simulate(h, L, EbN0_dB, kind, Nb=400_000):
    out = []
    for e in EbN0_dB:
        N0 = 10**(-e/10)                          # Eb = 1 (BPSK), noise variance N0/2 per real dim
        w, d = design(h, L, None if kind == "ZF" else N0/2)
        b = rng.integers(0, 2, Nb); s = 2*b - 1.0
        r = np.convolve(s, h)[:Nb] + np.sqrt(N0/2)*rng.standard_normal(Nb)
        if kind == "none":
            k = np.argmax(np.abs(h)); z = np.roll(np.convolve(s, h)[:Nb] + 0, 0)
            z = r[k:]; bb = b[:Nb-k]
        else:
            z = np.convolve(r, w)[d:d+Nb-d]; bb = b[:Nb-d]
        out.append(np.mean((z[:bb.size] > 0) != bb))
    return np.array(out)

EbN0 = np.arange(0, 31, 3)
L = 11
plt.figure(figsize=(8, 4.8))
plt.semilogy(EbN0, norm.sf(np.sqrt(2*10**(EbN0/10))), "k-", label="AWGN bound (no ISI)")
for h, nm, ls in [(hB, "Channel B", "-"), (hA, "Channel A", "--")]:
    for kind, mk in [("none", "o"), ("ZF", "s"), ("MMSE", "^")]:
        ber = simulate(h, L, EbN0, kind)
        plt.semilogy(EbN0, np.maximum(ber, 1e-6), mk + ls, ms=5, label=f"{nm}: {kind}")
        print(nm, kind, " ".join(f"{x:.1e}" for x in ber))
plt.ylim(1e-6, 0.6); plt.xlabel("Eb/N0 (dB)"); plt.ylabel("BER")
plt.title("BPSK over ISI channels with 11-tap linear equalizers"); plt.grid(True, which="both", alpha=0.3)
plt.legend(fontsize=7, ncol=2); plt.tight_layout(); plt.savefig("lab09_ber.png", dpi=150)

# Frequency responses: channel, ZF, MMSE and overall
f = np.linspace(-0.5, 0.5, 512)
def freqz(x): return np.abs(np.exp(-2j*np.pi*np.outer(f, np.arange(len(x)))) @ x)
wz, _ = design(hB, L); wm, _ = design(hB, L, 10**(-15/10)/2)
plt.figure(figsize=(8, 3.8))
plt.plot(f, 20*np.log10(freqz(hB) + 1e-6), label="|H(f)| channel B")
plt.plot(f, 20*np.log10(freqz(wz)), label="ZF equalizer")
plt.plot(f, 20*np.log10(freqz(wm)), label="MMSE equalizer (15 dB)")
plt.plot(f, 20*np.log10(freqz(np.convolve(hB, wz)) + 1e-6), ":", label="Channel x ZF")
plt.ylim(-40, 30); plt.xlabel("Normalised frequency f T"); plt.ylabel("Magnitude (dB)")
plt.title("Spectral null of channel B and the equalizer responses"); plt.grid(alpha=0.3); plt.legend(fontsize=8)
plt.tight_layout(); plt.savefig("lab09_freq.png", dpi=150)
print("ZF noise enhancement sum|w|^2 =", round(np.sum(wz**2), 2), "; MMSE(15 dB) sum|w|^2 =", round(np.sum(wm**2), 2))

# Signal-space 'eye': equalizer output samples before/after, Eb/N0 = 20 dB
Nb = 3000; b = rng.integers(0, 2, Nb); s = 2*b - 1.0; N0 = 10**(-2)
r = np.convolve(s, hB)[:Nb] + np.sqrt(N0/2)*rng.standard_normal(Nb)
wm, d = design(hB, L, N0/2); z = np.convolve(r, wm)[d:d+Nb]
fig, ax = plt.subplots(1, 2, figsize=(8, 3))
ax[0].hist(r, 120, color="tab:red"); ax[0].set_title("Before equalization (channel B)")
ax[1].hist(z, 120, color="tab:green"); ax[1].set_title("After 11-tap MMSE equalizer")
for a in ax: a.set_xlabel("Sample value"); a.set_xlim(-2.5, 2.5)
plt.tight_layout(); plt.savefig("lab09_eye.png", dpi=150)

# Effect of number of taps at 15 dB
print("taps  BER_ZF(15dB)  BER_MMSE(15dB)  [channel B]")
for Lt in [3, 5, 11, 21, 31]:
    print(Lt, f"{simulate(hB, Lt, [15], 'ZF')[0]:.2e}", f"{simulate(hB, Lt, [15], 'MMSE')[0]:.2e}")
