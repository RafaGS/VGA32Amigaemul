#!/usr/bin/env python3
"""
make_a1000_bootrom_header.py — génère assets/a1000_boot.h depuis VOTRE ROM d'amorçage d'Amiga 1000.

La ROM d'amorçage de l'A1000 (8 Ko) est protégée par le droit d'auteur : dumpez-la depuis votre
propre machine ou utilisez une copie légitimement obtenue. Le fichier peut faire 8 Ko ou être complété
à 64 Ko par des 0xFF (cas courant) : seuls les 8 premiers Ko comptent.

Usage:
    python3 tools/make_a1000_bootrom_header.py A1000_bootstrap_ROM.rom assets

Le a1000_boot.h généré ne doit JAMAIS être committé. Il n'est utilisé que par l'env
`ttgo-vga32-a1000` (le Kickstart, lui, se charge depuis le disque `kick.adf` de la carte SD).
"""
import sys, os, zlib

BOOT_SIZE = 8192

def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    rom = open(sys.argv[1], "rb").read()
    outdir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "assets")
    if len(rom) < BOOT_SIZE:
        print(f"ERREUR : {len(rom)} octets, il en faut au moins {BOOT_SIZE}."); sys.exit(1)
    if len(rom) > BOOT_SIZE and set(rom[BOOT_SIZE:]) - {0xFF}:
        print("ATTENTION : au-delà de 8 Ko le fichier contient autre chose que 0xFF ; seuls 8 Ko sont utilisés.")
    rom = rom[:BOOT_SIZE]
    # vecteurs de reset d'une ROM d'amorçage d'A1000 : SSP = $11114EF9 (marqueur), PC = $F8xxxx
    if rom[0:4] != bytes.fromhex("11114ef9") or rom[4] != 0x00 or rom[5] != 0xF8:
        print("ATTENTION : les vecteurs de reset ne ressemblent pas à ceux d'une ROM d'amorçage d'A1000.")
    crc = zlib.crc32(rom) & 0xFFFFFFFF
    print(f"ROM d'amorçage (8 Ko) CRC32 : {crc:08X}")
    os.makedirs(outdir, exist_ok=True)
    out = os.path.join(outdir, "a1000_boot.h")
    with open(out, "w") as f:
        f.write("// a1000_boot.h — généré par tools/make_a1000_bootrom_header.py depuis VOTRE ROM.\n"
                "// NE PAS COMMITTER NI REDISTRIBUER : la ROM d'amorçage est protégée.\n")
        f.write("#pragma once\n#include <stdint.h>\n")
        f.write(f"#define A1000_BOOT_ROM_SIZE {len(rom)}u\n#define A1000_BOOT_ROM_CRC 0x{crc:08x}u\n")
        f.write("static const uint8_t a1000_boot_rom[] = {\n")
        for i in range(0, len(rom), 24):
            f.write("  " + ",".join(str(b) for b in rom[i:i + 24]) + ",\n")
        f.write("};\n")
    print(f"Écrit : {out}")

if __name__ == "__main__":
    main()
