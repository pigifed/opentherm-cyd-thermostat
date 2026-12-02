#!/usr/bin/env python3
"""Compare the ngspice results with OpenTherm v2.2 and print a verdict.

    ngspice -b opentherm_master.cir      # writes idle.dat, mark.dat, tran.dat
    python3 hardware/kicad/sim/check.py

Exits 1 if any check fails, so it can gate a build.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# spec limits (OpenTherm v2.2, thermostat side)
VLOW_MAX = 7.0
VHIGH_MIN, VHIGH_MAX = 15.0, 18.0
ITH_MIN, ITH_MAX = 11.5, 14.5
ILOW = (5.0, 9.0)      # boiler low current, mA
IHIGH = (17.0, 23.0)   # boiler high current, mA


def load_sweep(name):
    """wrdata files: two vectors, so four columns (scale, value) x2."""
    out = {}
    with open(os.path.join(HERE, name)) as f:
        for line in f:
            v = [float(x) for x in line.split()]
            if len(v) >= 4:
                out[round(v[0] * 1000.0, 3)] = (v[1], v[3] * 1000.0)
    return out


def window(table, lo, hi):
    return [table[k][0] for k in table if lo <= k <= hi]


def threshold(table):
    """Bus current (mA) where the RX opto LED reaches 1 mA."""
    prev = None
    for k in sorted(table):
        i, led = table[k]
        if led >= 1.0:
            if prev is None:
                return k
            k0, led0 = prev
            return k0 + (k - k0) * (1.0 - led0) / (led - led0)
        prev = (k, led)
    return None


def transient(name):
    pts = []
    with open(os.path.join(HERE, name)) as f:
        for line in f:
            v = [float(x) for x in line.split()]
            if len(v) >= 2:
                pts.append((v[0], v[1]))
    lo = min(v for _, v in pts)
    hi = max(v for _, v in pts)

    def edge(t0, t1, rising):
        seg = [(t, v) for t, v in pts if t0 <= t <= t1]
        l10, l90 = lo + 0.1 * (hi - lo), lo + 0.9 * (hi - lo)

        def cross(level):
            for (ta, va), (tb, vb) in zip(seg, seg[1:]):
                if rising and va < level <= vb:
                    return ta + (tb - ta) * (level - va) / (vb - va)
                if not rising and va > level >= vb:
                    return ta + (tb - ta) * (va - level) / (va - vb)

        a, b = (cross(l10), cross(l90)) if rising else (cross(l90), cross(l10))
        return 1e6 * (b - a) if a is not None and b is not None else None

    return lo, hi, edge(0.0019, 0.0023, False), edge(0.0025, 0.0029, True)


def main():
    idle = load_sweep("idle.dat")
    mark = load_sweep("mark.dat")
    vlow = window(idle, *ILOW)
    vlow_worst = max(window(idle, *IHIGH))
    vhigh = window(mark, *IHIGH)
    ith = threshold(idle)
    tlo, thi, tfall, trise = transient("tran.dat")

    checks = [
        (f"Vlow, Ilow {ILOW[0]:.0f}-{ILOW[1]:.0f} mA", f"{min(vlow):.2f}-{max(vlow):.2f} V",
         f"<= {VLOW_MAX:.1f} V", max(vlow) <= VLOW_MAX),
        (f"Vlow, worst case at {IHIGH[1]:.0f} mA", f"{vlow_worst:.2f} V",
         f"<= {VLOW_MAX:.1f} V", vlow_worst <= VLOW_MAX),
        (f"Vhigh, Ihigh {IHIGH[0]:.0f}-{IHIGH[1]:.0f} mA", f"{min(vhigh):.2f}-{max(vhigh):.2f} V",
         f"{VHIGH_MIN:.0f}-{VHIGH_MAX:.0f} V", VHIGH_MIN <= min(vhigh) and max(vhigh) <= VHIGH_MAX),
        ("RX threshold (LED 1 mA)", f"{ith:.1f} mA" if ith else "n/a",
         f"{ITH_MIN:.1f}-{ITH_MAX:.1f} mA", ith is not None and ITH_MIN <= ith <= ITH_MAX),
        ("Keying Vlow / Vhigh", f"{tlo:.2f} / {thi:.2f} V",
         f"<= {VLOW_MAX:.0f} / {VHIGH_MIN:.0f}-{VHIGH_MAX:.0f} V",
         tlo <= VLOW_MAX and VHIGH_MIN <= thi <= VHIGH_MAX),
        ("Switching 10-90 %", f"{tfall:.1f} / {trise:.1f} us" if tfall and trise else "n/a",
         "<< 500 us (bit)", tfall is not None and trise is not None and max(tfall, trise) < 50),
    ]

    w = max(len(c[0]) for c in checks)
    ok = True
    for name, got, spec, passed in checks:
        ok &= passed
        print(f"{'PASS' if passed else 'FAIL'}  {name:<{w}}  {got:>14}   spec {spec}")
    print("\nmodels: 1N4148 + generic zeners/PNP, PC817C at CTR = 1 (low end), boiler "
          "current source 5..23 mA.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
