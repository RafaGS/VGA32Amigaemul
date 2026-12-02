#!/usr/bin/env python3
"""
make_kick_adf.py — crée un disque Kickstart d'Amiga 1000 (ADF 880 Ko) depuis une ROM de 256 Ko.

Format lu par la ROM d'amorçage de l'A1000 : secteur 0 = « KICK » (+ zéros), secteurs 1..512 = image
Kickstart de 256 Ko brute, le reste vide. Le résultat se copie sur la SD sous le nom kick.adf
(env ttgo-vga32-a1000). Fonctionne avec n'importe quel Kickstart de 256 Ko (1.2, 1.3, KickSlopStart...).

Usage:  python3 tools/make_kick_adf.py <kickstart_256k.rom> [kick.adf]
"""
import sys

ROM_SIZE, ADF_SIZE = 0x40000, 901120

def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    rom = open(sys.argv[1], "rb").read()
    if len(rom) != ROM_SIZE:
        print(f"ERREUR : {len(rom)} octets, il en faut {ROM_SIZE} (256 Ko)."); sys.exit(1)
    if rom[0:2] != bytes.fromhex("1111") and rom[0:4] != bytes.fromhex("11114ef9"):
        print("ATTENTION : l'en-tête n'est pas $11114EF9 ; la ROM d'amorçage le teste avant de démarrer le WCS.")
    adf = bytearray(ADF_SIZE)
    adf[0:4] = b"KICK"
    adf[512:512 + ROM_SIZE] = rom
    out = sys.argv[2] if len(sys.argv) > 2 else "kick.adf"
    open(out, "wb").write(adf)
    print(f"Écrit : {out} ({ADF_SIZE} octets)")

if __name__ == "__main__":
    main()
