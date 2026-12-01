# Lab 3 - Outdoor (Hata, COST-231, log-distance) and indoor (ITU-R P.1238) path loss
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import brentq

def a_hm(f, hm):                       # mobile antenna correction, small/medium city
    return (1.1*np.log10(f) - 0.7)*hm - (1.56*np.log10(f) - 0.8)

def hata(d, f=900, hb=30, hm=1.5, env="urban"):   # d in km, f in MHz
    L = 69.55 + 26.16*np.log10(f) - 13.82*np.log10(hb) - a_hm(f, hm) + (44.9 - 6.55*np.log10(hb))*np.log10(d)
    if env == "suburban": L -= 2*np.log10(f/28)**2 + 5.4
    if env == "open":     L -= 4.78*np.log10(f)**2 - 18.33*np.log10(f) + 40.94
    return L

def cost231(d, f=1800, hb=30, hm=1.5, Cm=0):
    return 46.3 + 33.9*np.log10(f) - 13.82*np.log10(hb) - a_hm(f, hm) + (44.9 - 6.55*np.log10(hb))*np.log10(d) + Cm

def logdist(d, n, f=900e6, d0=0.1):    # d, d0 in km; PL(d0) = free-space loss at d0
    lam = 3e8/f
    return 20*np.log10(4*np.pi*d0*1e3/lam) + 10*n*np.log10(d/d0)

def itu1238(d, nfloors, f=2400, N=30):  # office: N = 30, Lf = 15 + 4(n-1)
    Lf = 0 if nfloors == 0 else 15 + 4*(nfloors - 1)
    return 20*np.log10(f) + N*np.log10(d) + Lf - 28

d = np.linspace(1, 20, 200)
plt.figure(figsize=(8, 4.5))
for env in ["urban", "suburban", "open"]:
    plt.plot(d, hata(d, env=env), label=f"Hata {env} (900 MHz)")
plt.plot(d, cost231(d), "--", label="COST-231 medium city (1800 MHz)")
plt.plot(d, cost231(d, Cm=3), "--", label="COST-231 metropolitan (1800 MHz)")
for n in [2, 3, 4]:
    plt.plot(d, logdist(d, n), ":", label=f"Log-distance n={n}")
plt.axhline(140, color="k", lw=1); plt.xscale("log")
plt.xlabel("Distance (km)"); plt.ylabel("Path loss (dB)"); plt.title("Outdoor path loss models (hb = 30 m, hm = 1.5 m)")
plt.grid(True, which="both", alpha=0.3); plt.legend(fontsize=7); plt.tight_layout(); plt.savefig("lab03_outdoor.png", dpi=150)

di = np.linspace(1, 50, 200)
plt.figure(figsize=(7, 3.8))
for nf in [0, 1, 2]:
    plt.plot(di, itu1238(di, nf), label=f"{nf} floor(s) between")
plt.xlabel("Distance (m)"); plt.ylabel("Path loss (dB)"); plt.title("ITU-R P.1238 indoor office model, 2.4 GHz")
plt.grid(alpha=0.3); plt.legend(); plt.tight_layout(); plt.savefig("lab03_indoor.png", dpi=150)

print("Hata vs COST-231 at 5 km: Hata urban 900 MHz = %.1f dB, COST-231 1800 MHz = %.1f dB" % (hata(5), cost231(5)))
print("Cell radius for max path loss 140 dB:")
models = {
    "Hata urban 900": lambda x: hata(x),
    "Hata suburban 900": lambda x: hata(x, env="suburban"),
    "Hata open 900": lambda x: hata(x, env="open"),
    "COST-231 medium 1800": lambda x: cost231(x),
    "COST-231 metro 1800": lambda x: cost231(x, Cm=3),
    "Log-distance n=3": lambda x: logdist(x, 3),
    "Log-distance n=4": lambda x: logdist(x, 4),
}
for k, f in models.items():
    r = brentq(lambda x: f(x) - 140, 0.01, 1000)
    print(f"  {k:22s}: R = {r:7.2f} km")
for nf in [0, 1, 2]:
    print(f"ITU P.1238, {nf} floors: PL(20 m) = {itu1238(20, nf):.1f} dB")
