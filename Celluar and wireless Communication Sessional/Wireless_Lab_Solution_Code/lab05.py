# Lab 5 - Rayleigh / Rician fading with Doppler (Clarke sum-of-sinusoids)
import numpy as np
import matplotlib.pyplot as plt
from scipy.special import j0
from scipy.stats import rayleigh, rice
from scipy.signal import welch

rng = np.random.default_rng(5)
fc = 900e6; c = 3e8; fs = 5000.0; T = 20.0
t = np.arange(0, T, 1/fs)

def clarke(fD, M=64):
    alpha = rng.uniform(0, 2*np.pi, M); phi = rng.uniform(0, 2*np.pi, M)
    h = np.zeros(t.size, complex)
    for a, p in zip(alpha, phi):
        h += np.exp(1j*(2*np.pi*fD*np.cos(a)*t + p))
    return h/np.sqrt(M)                         # E|h|^2 = 1

def rician(fD, K):
    los = np.exp(1j*(2*np.pi*fD*np.cos(np.pi/4)*t))
    return np.sqrt(K/(K+1))*los + np.sqrt(1/(K+1))*clarke(fD)

speeds = [5, 60, 120]
h = {}
fig, ax = plt.subplots(figsize=(8, 3.8))
for v in speeds:
    fD = v/3.6*fc/c; h[v] = clarke(fD)
    n = int(0.5*fs)
    ax.plot(t[:n]*1e3, 20*np.log10(np.abs(h[v][:n])), lw=0.8, label=f"v={v} km/h, fD={fD:.1f} Hz")
ax.set_xlabel("Time (ms)"); ax.set_ylabel("Envelope (dB)"); ax.set_ylim(-40, 10)
ax.set_title("Rayleigh fading envelope (fc = 900 MHz)"); ax.legend(fontsize=8); ax.grid(alpha=0.3)
plt.tight_layout(); plt.savefig("lab05_envelope.png", dpi=150)

# Envelope pdfs
fig, ax = plt.subplots(1, 2, figsize=(9, 3.6))
r = np.abs(h[60]); x = np.linspace(0, 3.5, 300)
ax[0].hist(r, 80, density=True, alpha=0.6, label="Simulated")
ax[0].plot(x, rayleigh.pdf(x, scale=np.sqrt(0.5)), "k", label="Rayleigh pdf ($\\Omega$=1)")
ax[0].set_title("Rayleigh (v = 60 km/h)"); ax[0].set_xlabel("r"); ax[0].legend(fontsize=8)
for KdB in [0, 3, 10]:
    K = 10**(KdB/10); hr = np.abs(rician(60/3.6*fc/c, K))
    s = np.sqrt(1/(2*(K+1))); b = np.sqrt(K/(K+1))/s
    ax[1].hist(hr, 80, density=True, alpha=0.35)
    ax[1].plot(x, rice.pdf(x, b, scale=s), label=f"K = {KdB} dB")
ax[1].set_title("Rician (histograms + theory)"); ax[1].set_xlabel("r"); ax[1].legend(fontsize=8)
plt.tight_layout(); plt.savefig("lab05_pdf.png", dpi=150)

# Level crossing rate and average fade duration (v = 60 km/h)
fD = 60/3.6*fc/c; rr = np.abs(h[60]); rrms = np.sqrt(np.mean(rr**2))
print(f"fD(60 km/h) = {fD:.2f} Hz")
print("rho(dB)  LCR_sim  LCR_th   AFD_sim(ms) AFD_th(ms)")
for rho_dB in [-20, -10, -5, 0, 3]:
    rho = 10**(rho_dB/20); R = rho*rrms
    below = rr < R
    ncross = np.sum((~below[:-1]) & below[1:]) / T
    afd_sim = np.mean(below)/ncross
    lcr = np.sqrt(2*np.pi)*fD*rho*np.exp(-rho**2)
    afd = (np.exp(rho**2) - 1)/(rho*fD*np.sqrt(2*np.pi))
    print(f"{rho_dB:6d} {ncross:8.2f} {lcr:8.2f} {afd_sim*1e3:10.2f} {afd*1e3:10.2f}")

# Autocorrelation and Doppler spectrum
hh = h[60]; maxlag = int(0.1*fs)
acf = np.array([np.mean(hh[k:]*np.conj(hh[:hh.size-k])).real for k in range(maxlag)])
tau = np.arange(maxlag)/fs
fig, ax = plt.subplots(1, 2, figsize=(9, 3.6))
ax[0].plot(tau*1e3, acf, label="Simulated"); ax[0].plot(tau*1e3, j0(2*np.pi*fD*tau), "k--", label="$J_0(2\\pi f_D\\tau)$")
ax[0].set_xlabel("Lag $\\tau$ (ms)"); ax[0].set_title("Autocorrelation"); ax[0].legend(fontsize=8); ax[0].grid(alpha=0.3)
f, P = welch(hh, fs, nperseg=4096, return_onesided=False); idx = np.argsort(f)
ax[1].plot(f[idx], 10*np.log10(P[idx]/P.max()))
ff = np.linspace(-fD*0.995, fD*0.995, 400); S = 1/np.sqrt(1-(ff/fD)**2)
ax[1].plot(ff, 10*np.log10(S/S.max()) , "k--", label="Clarke U-shape (scaled)")
ax[1].set_xlim(-2*fD, 2*fD); ax[1].set_ylim(-40, 3); ax[1].set_xlabel("Frequency (Hz)"); ax[1].set_title("Doppler spectrum")
ax[1].legend(fontsize=8); ax[1].grid(alpha=0.3)
plt.tight_layout(); plt.savefig("lab05_acf_psd.png", dpi=150)

# Coherence bandwidth / time
sigma_tau = 2e-6
Bc50 = 1/(5*sigma_tau); Bc90 = 1/(50*sigma_tau)
for v in speeds:
    fDv = v/3.6*fc/c
    print(f"v={v:3d} km/h: fD={fDv:6.2f} Hz, Tc=0.423/fD={0.423/fDv*1e3:8.2f} ms")
print(f"Bc(50%) = {Bc50/1e3:.0f} kHz, Bc(90%) = {Bc90/1e3:.0f} kHz, Ts(200 kHz) = {1/200e3*1e6:.0f} us")
