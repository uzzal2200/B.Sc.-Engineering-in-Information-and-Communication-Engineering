# Lab 7 - Handoff decision algorithms between two base stations
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
Pt = 43.0; fc = 900e6; lam = 3e8/fc; d0 = 100.0; n = 3.5
PL0 = 20*np.log10(4*np.pi*d0/lam)
D = 2000.0; v = 20.0; dx = 1.0                     # sample every 1 m (50 ms)
x = np.arange(10, D - 10 + dx, dx)
sigma, dcorr = 6.0, 50.0                           # Gudmundson shadowing

def shadow():
    rho = np.exp(-dx/dcorr); s = np.empty(x.size); s[0] = sigma*rng.standard_normal()
    for k in range(1, x.size):
        s[k] = rho*s[k-1] + sigma*np.sqrt(1 - rho**2)*rng.standard_normal()
    return s

def rss(dist): return Pt - (PL0 + 10*n*np.log10(np.maximum(dist, 10)/d0))

def run(rule, H=0.0, T=-68.0, win=1, ttt=0):
    r1 = rss(x) + shadow(); r2 = rss(D - x) + shadow()
    if win > 1:                                    # moving-average filter of RSS
        k = np.ones(win)/win
        r1 = np.convolve(r1, k, "full")[:x.size]; r2 = np.convolve(r2, k, "full")[:x.size]
    serv, cnt, where, timer = 1, 0, [], 0
    for i in range(x.size):
        cur, oth = (r1[i], r2[i]) if serv == 1 else (r2[i], r1[i])
        if rule == "relative":    cond = oth > cur
        elif rule == "threshold": cond = (cur < T) and (oth > cur)
        elif rule == "hyst":      cond = oth > cur + H
        elif rule == "thr+hyst":  cond = (cur < T) and (oth > cur + H)
        timer = timer + 1 if cond else 0
        if timer > ttt:
            serv = 2 if serv == 1 else 1; cnt += 1; where.append(x[i]); timer = 0
    return cnt, where, r1, r2

runs = 200
cases = [("relative", {}), ("threshold", {}), ("hyst", {"H": 0}), ("hyst", {"H": 3}), ("hyst", {"H": 6}),
         ("thr+hyst", {"H": 3}), ("hyst", {"H": 3, "win": 10}), ("hyst", {"H": 3, "ttt": 5}),
         ("hyst", {"H": 3, "win": 10, "ttt": 5})]
print(f"{'Rule':32s} {'mean #HO':>9s} {'mean 1st-HO pos (m)':>20s}")
for rule, kw in cases:
    c, firsts = [], []
    for _ in range(runs):
        cnt, where, _, _ = run(rule, **kw); c.append(cnt)
        if where: firsts.append(where[0])
    print(f"{rule + ' ' + str(kw):32s} {np.mean(c):9.2f} {np.mean(firsts):20.0f}")

cnt, where, r1, r2 = run("hyst", H=3)
_, _, f1, f2 = run("hyst", H=3, win=10)
plt.figure(figsize=(8, 4))
plt.plot(x, r1, lw=0.7, label="RSS from BS1"); plt.plot(x, r2, lw=0.7, label="RSS from BS2")
for w in where: plt.axvline(w, color="r", lw=0.6, alpha=0.7)
plt.axhline(-68, color="k", ls=":", lw=1, label="Threshold -68 dBm")
plt.xlabel("Mobile position (m)"); plt.ylabel("RSS (dBm)")
plt.title(f"RSS along the route; red lines = handoffs with H = 3 dB ({cnt} handoffs)")
plt.grid(alpha=0.3); plt.legend(fontsize=8); plt.tight_layout(); plt.savefig("lab07_handoff.png", dpi=150)
