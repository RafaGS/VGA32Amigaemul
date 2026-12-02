#!/usr/bin/env python3
"""Verifica el volcado de chip RAM de test/mkrom_chipram.py. Uso : check_chipram.py <dump> 256|512"""
import sys

ram = open(sys.argv[1], "rb").read()
kb = int(sys.argv[2]) if len(sys.argv) > 2 else 512
def l(a): return int.from_bytes(ram[a:a + 4], "big")

checks = [
    (f"el volcado ocupa {kb} KB", len(ram), kb * 1024),
    ("fin de la ROM de prueba alcanzado", l(0x204), 0x600DF00D),
    (f"relectura de $100 con {kb} KB", l(0x200), 0x11112222 if kb == 512 else 0x33334444),
]
if kb == 512:
    checks.append(("$40100 conserva su propio valor", l(0x40100), 0x33334444))
ok = True
for name, got, want in checks:
    good = got == want
    ok &= good
    print(f"{'OK ' if good else 'FAIL'} {name}: {got:X} esperado {want:X}")
sys.exit(0 if ok else 1)
