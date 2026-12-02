#!/usr/bin/env python3
"""Verifie le dump chip RAM de test/mkrom_a1000wcs.py (A1000 niveau 2 : ROM d'amorçage + WCS)."""
import sys

ram = open(sys.argv[1] if len(sys.argv) > 1 else "a1000wcs.ram", "rb").read()
def l(a): return int.from_bytes(ram[a:a + 4], "big")

checks = [
    ("WCS inscriptible avant protection",            l(0x100), 0xCAFEBABE),
    ("$F80000 = ROM d'amorçage (mode amorçage)",      l(0x104), 0x12345678),
    ("écriture WCS protégé ignorée",                 l(0x108), 0xCAFEBABE),
    ("$F80000 = miroir du WCS une fois protégé",      l(0x10C), 0xCAFEBABE),
    ("RESET : ROM d'amorçage revenue en $F80000",     l(0x110), 0x12345678),
    ("RESET : WCS conservé",                          l(0x114), 0xCAFEBABE),
    ("fin atteinte",                                  l(0x118), 0x600DF00D),
]
ok = True
for name, got, want in checks:
    good = got == want
    ok &= good
    print(f"{'OK ' if good else 'FAIL'} {name}: {got:X} atteso {want:X}")
sys.exit(0 if ok else 1)
