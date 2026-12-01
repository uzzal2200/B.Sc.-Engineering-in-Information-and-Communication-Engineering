# Lab 12 - Pure ALOHA, slotted ALOHA, non-persistent and 1-persistent CSMA
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(12)
G = np.linspace(0.05, 3, 30)          # offered load (attempts per packet time, incl. retransmissions)
Tsim = 20_000.0                        # simulated time in packet durations

def pure_aloha(G):
    t = np.cumsum(rng.exponential(1/G, int(G*Tsim*1.2) + 10)); t = t[t < Tsim]
    gap_prev = np.diff(np.r_[-np.inf, t]); gap_next = np.diff(np.r_[t, np.inf])
    return np.sum((gap_prev > 1) & (gap_next > 1))/Tsim

def slotted_aloha(G):
    n = rng.poisson(G, int(Tsim)); return np.mean(n == 1)

def np_csma(G, a):
    """Non-persistent CSMA (Kleinrock-Tobagi model). Busy period starts at an arrival on an idle channel;
    arrivals within the vulnerable period a also transmit (collision); others sense busy and back off."""
    t = 0.0; succ = 0.0
    while t < Tsim:
        t += rng.exponential(1/G)                       # idle period
        arr = np.cumsum(rng.exponential(1/G, 20)); arr = arr[arr <= a]
        if arr.size == 0: succ += 1; t += 1 + a
        else:             t += arr[-1] + 1 + a          # collision: busy until last start + 1 + a
    return succ/t

def p1_csma(G, a):
    """1-persistent CSMA: stations that sense a busy channel all transmit when it becomes idle."""
    t = 0.0; succ = 0.0; waiting = 0
    while t < Tsim:
        if waiting == 0:
            t += rng.exponential(1/G); starters = 1
        else:
            starters = waiting
        arr = np.cumsum(rng.exponential(1/G, 20)); arr = arr[arr <= a]
        starters += arr.size
        last = arr[-1] if arr.size else 0.0
        busy = last + 1 + a
        if starters == 1: succ += 1
        waiting = rng.poisson(G*(busy - a))            # arrivals that found the channel busy
        t += busy
    return succ/t

S = {"Pure ALOHA": [pure_aloha(g) for g in G], "Slotted ALOHA": [slotted_aloha(g) for g in G]}
for a in [0.01, 0.1]:
    S[f"NP-CSMA a={a}"] = [np_csma(g, a) for g in G]
    S[f"1P-CSMA a={a}"] = [p1_csma(g, a) for g in G]

th = {"Pure ALOHA": G*np.exp(-2*G), "Slotted ALOHA": G*np.exp(-G)}
for a in [0.01, 0.1]:
    th[f"NP-CSMA a={a}"] = G*np.exp(-a*G)/(G*(1 + 2*a) + np.exp(-a*G))

plt.figure(figsize=(8, 4.6))
cols = {}
for k, v in S.items():
    ln, = plt.plot(G, v, "o", ms=3); cols[k] = ln.get_color()
    if k in th: plt.plot(G, th[k], "-", color=cols[k], label=k + " (sim o, theory -)")
    else:       plt.plot(G, v, "--", color=cols[k], label=k + " (sim)")
plt.xlabel("Offered load G (packets per packet time)"); plt.ylabel("Throughput S"); plt.title("Random access throughput")
plt.grid(alpha=0.3); plt.legend(fontsize=7); plt.tight_layout(); plt.savefig("lab12_throughput.png", dpi=150)

print("Protocol            S_max(sim)  at G   S_max(theory)")
for k, v in S.items():
    i = int(np.argmax(v)); ts = f"{np.max(th[k]):.3f}" if k in th else "  -"
    print(f"{k:18s} {v[i]:9.3f} {G[i]:6.2f}   {ts}")

# Delay vs throughput (mean backoff K = 5 packet times); E[attempts] = G/S
K = 5
plt.figure(figsize=(7.5, 4))
for k in ["Pure ALOHA", "Slotted ALOHA", "NP-CSMA a=0.01", "NP-CSMA a=0.1"]:
    Gs = np.linspace(0.01, 3, 300)
    Sx = {"Pure ALOHA": Gs*np.exp(-2*Gs), "Slotted ALOHA": Gs*np.exp(-Gs)}.get(k)
    if Sx is None:
        a = float(k.split("=")[1]); Sx = Gs*np.exp(-a*Gs)/(Gs*(1 + 2*a) + np.exp(-a*Gs))
    stable = Gs <= Gs[np.argmax(Sx)]                   # stable branch only
    D = 1 + (Gs/Sx - 1)*(1 + K) + (0.5 if k == "Slotted ALOHA" else 0)
    plt.semilogy(Sx[stable], D[stable], label=k)
plt.xlabel("Throughput S"); plt.ylabel("Mean delay (packet times)"); plt.title("Delay-throughput (mean backoff 5 packet times)")
plt.grid(True, which="both", alpha=0.3); plt.legend(fontsize=8); plt.tight_layout(); plt.savefig("lab12_delay.png", dpi=150)
