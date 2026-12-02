#!/usr/bin/env python3
"""ROM sintetica : tamaño de la chip RAM (256 o 512 KB). Quita el overlay, escribe $11112222 en $100 y
$33334444 en $40100, y relee $100 (+ comprueba el espejo). Resultado en chip RAM :
  $200 = valor releido de $100  (512 KB : $11112222 ; 256 KB : $33334444, $40100 es espejo de $100)
  $204 = $600DF00D (fin alcanzado)
Se verifica con test/check_chipram.py <dump> 256|512."""
import sys

H = bytes.fromhex
code = b"".join([
    H("4FF90003F000"),            # lea $3F000,sp  (dentro de 256 KB)
    H("13FC000300BFE201"),        # move.b #3,$BFE201   (DDRA)
    H("13FC000200BFE001"),        # move.b #2,$BFE001   (OVL=0)
    H("21FC111122220100"),        # move.l #$11112222,$100.w
    H("23FC3333444400040100"),    # move.l #$33334444,$40100.l
    H("20380100"),                # move.l $100.w,d0
    H("21C00200"),                # move.l d0,$200.w
    H("21FC600DF00D0204"),        # move.l #$600DF00D,$204.w
    H("60FE"),                    # bra *
])
rom = bytearray(0x40000)
rom[0:8] = H("11114EF900FC0010")
rom[0x10:0x10 + len(code)] = code
out = sys.argv[1] if len(sys.argv) > 1 else "testrom_chipram.bin"
open(out, "wb").write(rom)
print(f"testrom_chipram: {len(code)} bytes de codigo")
