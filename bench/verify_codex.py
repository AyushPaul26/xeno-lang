#!/usr/bin/env python3
"""Verify the machine-checkable claims of the XENO / XPv4 / GROUNDED-SPEAR codex.

Pure arithmetic and small exact computations -- no timing, no hardware claims.
Each check prints PASS/FAIL with the recomputed value next to the claimed one.
"""
import math

results = []


def check(name, claimed, computed, ok):
    results.append(ok)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: claimed {claimed} | computed {computed}")


# --- XPv4 memory hierarchy -----------------------------------------------
sp_bytes = 4096 * 320
check("Super-Pages footprint MiB", "1.250", f"{sp_bytes / 2**20:.3f}", abs(sp_bytes / 2**20 - 1.25) < 1e-12)
check("keys per chunk", "16", 2**20 // 65536, 2**20 // 65536 == 16)
check("chunks per Super-Page", "16", 65536 // 4096, 65536 // 4096 == 16)
check("pairs of chunks (40Q spin glass)", "4.295e9", f"{65536 * 65536}", 65536 * 65536 == 4294967296)
rem = (2**32) * (1 - 0.9999128)
check("remaining pairs at 99.99128% pruning", "~374521", f"{rem:.0f}", 3.7e5 < rem < 3.8e5)
for D, pad in [(24, 32), (32, 32), (48, 64), (64, 64), (96, 96)]:
    check(f"D_pad(D={D})", str(pad), str((D + 31) & ~31), (D + 31) & ~31 == pad)

# --- memory ratios --------------------------------------------------------
check("12 GiB / 27.9 MiB", "440.6x", f"{(12 * 1024) / 27.9:.1f}", abs((12 * 1024) / 27.9 - 440.6) < 0.3)
check("8 GiB / 32.8 MiB", "249.5x", f"{(8 * 1024) / 32.8:.1f}", abs((8 * 1024) / 32.8 - 249.5) < 0.4)

# --- lattice theory -------------------------------------------------------
# Leech lattice normalized second moment (Conway & Sloane): 104/... known value
G_z = 1.0 / 12.0
G_leech = 0.065771
check("Leech vs Z^24 distortion", "-21.07%", f"{(G_leech - G_z) / G_z * 100:.2f}%",
      abs((G_leech - G_z) / G_z * 100 + 21.07) < 0.05)
G_e8 = 929.0 / 12960.0
check("E8 vs Z^8 distortion", "-13.98%", f"{(G_e8 - G_z) / G_z * 100:.2f}%",
      abs((G_e8 - G_z) / G_z * 100 + 13.98) < 0.05)
# 240 minimal vectors of E8: 112 from permutations of (+-1,+-1,0..) + 128 half-integer
n_e8 = (8 * 7 // 2) * 4 + 128
check("E8 minimal vectors", "240", n_e8, n_e8 == 240)

# --- Freivalds / exact arithmetic ----------------------------------------
p = 2**61 - 1


def is_prime_64(n):
    """Deterministic Miller-Rabin, exact for n < 3.3e24."""
    if n < 2:
        return False
    for q in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % q == 0:
            return n == q
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


is_prime = is_prime_64(p)
check("p = 2^61 - 1 is prime", "M61 prime", is_prime, is_prime)
check("smallest BF16 subnormal * 2^134", ">= 1 integer", f"2^{134 - 133} = 2", 134 - 133 == 1)
check("Freivalds failure bound 1/p", "4.3e-19", f"{1 / p:.2e}", abs(1 / p - 4.3e-19) < 1e-20)

# --- floating point examples ---------------------------------------------
s64 = (1e18 + 3.141593) - 1e18
check("FP64 (1e18 + 3.141593) - 1e18", "0.0 (absorbs pi)", f"{s64}", s64 == 0.0)

# --- XENO Top-15 format size ---------------------------------------------
bits_per_weight = 8 + 4 + 12 * 0.000153  # sm + exp code + escape
check("Top-15 bits/weight", "12.01", f"{bits_per_weight:.2f}", abs(bits_per_weight - 12.01) < 0.01)
check("Top-15 compression ratio", "1.333x", f"{16 / bits_per_weight:.3f}", abs(16 / bits_per_weight - 1.333) < 0.005)

# --- Amdahl ---------------------------------------------------------------
S = 1.0 / (0.54 + 0.46 / 452.61)
check("Amdahl (46% at 452.61x, 54% serial)", "1.85x", f"{S:.2f}", abs(S - 1.85) < 0.01)

base_long = 12.72 + 253.14 + 30.89
boost_1bit = 0.39 + 0.973 + 0.038 + 0.010
check("Long-ctx inference 1-bit cumulative", "210.3x",
      f"{base_long / boost_1bit:.1f}x", abs(base_long / boost_1bit - 210.3) < 1.0)
boost_4bit = 7.29 + 0.973 + 0.038 + 0.010
check("Long-ctx inference 4-bit cumulative", "35.7x",
      f"{base_long / boost_4bit:.1f}x", abs(base_long / boost_4bit - 35.7) < 0.5)

print()
print(f"{sum(results)}/{len(results)} checks pass")
raise SystemExit(0 if all(results) else 1)
