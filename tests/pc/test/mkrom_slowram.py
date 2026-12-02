#!/usr/bin/env python3
"""ROM sintetica : sonde de la slow RAM en $C00000 (A500 : présente ; A1000 : absente).
Retire l'overlay, écrit $A5A5A5A5 en $C00000, le relit et range le résultat en chip RAM :
  $100 = valeur relue (A500 : $A5A5A5A5 ; A1000 : 0, rien ne répond), $104 = $600DF00D (fin atteinte).
Vérifie avec test/check_slowram.py <dump> a500|a1000."""
import sys

H = bytes.fromhex
code = b"".join([
    H("4FF90007F000"),        # lea $7F000,sp
    H("13FC000300BFE201"),    # move.b #3,$BFE201   (DDRA : PA0 et PA1 en sortie)
    H("13FC000200BFE001"),    # move.b #2,$BFE001   (OVL=0)
    H("23FCA5A5A5A500C00000"),# move.l #$A5A5A5A5,$C00000.l
    H("203900C00000"),        # move.l $C00000.l,d0
    H("21C00100"),            # move.l d0,$100.w
    H("21FC600DF00D0104"),    # move.l #$600DF00D,$104.w
    H("60FE"),                # bra *
])
rom = bytearray(0x40000)
rom[0:8] = H("11114EF900FC0010")  # SSP=$11114EF9, PC=$FC0010 (comme les autres sentinelles)
rom[0x10:0x10 + len(code)] = code
out = sys.argv[1] if len(sys.argv) > 1 else "testrom_slowram.bin"
open(out, "wb").write(rom)
print(f"testrom_slowram: {len(code)} byte di codice")
