#!/usr/bin/env python3
"""ROM d'amorçage synthétique A1000 (niveau 2, 8 Ko) : teste le WCS sans aucune ROM Commodore.
Vecteurs : SSP=$12345678, PC=$F80100. Depuis la ROM : écrit $CAFEBABE dans le WCS ($FC0000), relit
$F80000 (1er mot de la ROM d'amorçage), puis copie une charge utile dans le WCS ($FC0100) et y saute.
La charge utile (dans le WCS, qui survit au /RESET) : écrit en $F80000 (protège le WCS), tente d'écrire
$DEADBEEF en $FC0000 (ignoré), relit $FC0000 et le miroir $F80000, fait RESET, puis relit $F80000
(ROM d'amorçage revenue) et $FC0000 (WCS conservé). Résultats en chip RAM :
  $100 $CAFEBABE  $104 $12345678  $108 $CAFEBABE  $10C $CAFEBABE  $110 $12345678  $114 $CAFEBABE  $118 $600DF00D
Vérifié par test/check_a1000wcs.py."""
import struct, sys

H = bytes.fromhex
payload = b"".join([
    H("33FC000000F80000"),         # move.w #0,$F80000.l        (protège le WCS)
    H("23FCDEADBEEF00FC0000"),     # move.l #$DEADBEEF,$FC0000.l (ignoré : protégé)
    H("203900FC0000"), H("21C00108"),   # move.l $FC0000.l,d0 ; move.l d0,$108.w
    H("203900F80000"), H("21C0010C"),   # move.l $F80000.l,d0 ; move.l d0,$10C.w (miroir WCS)
    H("4E70"),                     # reset
    H("13FC000300BFE201"), H("13FC000200BFE001"),   # DDRA=3, PRA=2 : overlay retiré
    H("203900F80000"), H("21C00110"),   # ROM d'amorçage revenue
    H("203900FC0000"), H("21C00114"),   # WCS conservé
    H("21FC600DF00D0118"),         # move.l #$600DF00D,$118.w
    H("60FE"),                     # bra *
])
payload += H("4E71") * ((-len(payload) % 4) // 2)

code = b"".join([
    H("4FF90007F000"),             # lea $7F000,sp
    H("13FC000300BFE201"), H("13FC000200BFE001"),   # overlay retiré
    H("23FCCAFEBABE00FC0000"),     # move.l #$CAFEBABE,$FC0000.l  (WCS inscriptible en mode amorçage)
    H("203900FC0000"), H("21C00100"),
    H("203900F80000"), H("21C00104"),   # 1er mot de la ROM d'amorçage
])
for i in range(0, len(payload), 4):
    code += H("23FC") + payload[i:i + 4] + struct.pack(">I", 0xFC0100 + i)
code += H("4EF900FC0100")          # jmp $FC0100.l

rom = bytearray(b"\xFF" * 0x2000)
rom[0:8] = struct.pack(">II", 0x12345678, 0x00F80100)
rom[0x100:0x100 + len(code)] = code
assert 0x100 + len(code) <= 0x2000
out = sys.argv[1] if len(sys.argv) > 1 else "testrom_a1000wcs.bin"
open(out, "wb").write(rom)
print(f"testrom_a1000wcs: {len(code)} octets de code, {len(payload)} de charge utile")
