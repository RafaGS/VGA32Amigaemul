#!/usr/bin/env python3
"""Verifica il dump chip RAM della ROM test/mkrom_slowram.py. Uso : check_slowram.py <dump> a500|a1000"""
import sys

ram = open(sys.argv[1], "rb").read()
model = sys.argv[2] if len(sys.argv) > 2 else "a500"
def l(a): return int.from_bytes(ram[a:a + 4], "big")

checks = [
    ("fin de la ROM de test atteinte", l(0x104), 0x600DF00D),
    ("relecture de $C00000 (" + model + ")", l(0x100), 0xA5A5A5A5 if model == "a500" else 0),
]
ok = True
for name, got, want in checks:
    good = got == want
    ok &= good
    print(f"{'OK ' if good else 'FAIL'} {name}: {got:X} atteso {want:X}")
sys.exit(0 if ok else 1)
