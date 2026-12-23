#!/usr/bin/env python3
"""Schema de topologie de DOOM3X10.DSC : 3 grappes de 10, 3 maitres T805,
GDS-II, noeuds 30-31 en pont. PDF A3 paysage.
Credit : Damien Carlier.

    python3 -I -B doom3x10.py doom3x10.dsc doom3x10.pdf
    python3 -I -B doom3x10.py b doom3x10b.dsc doom3x10b.pdf   (variante b)

Verifie que les fils dessines sont exactement les LINK du .dsc.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from topopdf import Schema, args, NOIR, BLEU, ROUGE  # noqa: E402

# variante b (2026-12-22, §18.35) : sans USER2, 1300 L0 va au lien 2 de la
# GDS-II ; usage : doom3x10.py b doom3x10b.dsc doom3x10b.pdf
VAR_B = len(sys.argv) == 4 and sys.argv[1] == "b"
if VAR_B:
    del sys.argv[1]
dsc, sortie = args("doom3x10.py [b] fichier.dsc sortie.pdf", 2)
S = 5.0            # demi-cote d'une boite de noeud
DX, DY = 20.0, 30.0
XC = [20.0, 142.0, 264.0]   # noeud 0 de chaque grappe
YM, YG = 40.0, 78.0         # rangee des maitres, de la GDS

P = Schema(420, 297, 12.0, 174.0)      # A3 paysage

# --- les trois grappes --------------------------------------------------
for c, X in enumerate(XC):
    b = 10 * c
    for j in range(5):
        x = X + j * DX
        P.noeud(x, 0, [str(b + j)])
        P.noeud(x, -DY, [str(b + 5 + j)])
        # rangee du haut : L0 gauche, L2 droite, L3 bas (centre), L1 bas droite
        P.attache(b + j, 0, x - S, 0, "G")
        P.attache(b + j, 2, x + S, 0, "D")
        P.attache(b + j, 3, x, -S, "B")
        P.attache(b + j, 1, x + 3.5, -S, "B")
        # rangee du bas : L0 gauche, L2 droite, L1 haut (centre), L3 haut gauche
        P.attache(b + 5 + j, 0, x - S, -DY, "G")
        P.attache(b + 5 + j, 2, x + S, -DY, "D")
        P.attache(b + 5 + j, 1, x, -DY + S, "H")
        P.attache(b + 5 + j, 3, x - 3.5, -DY + S, "H")
    P.texte(X + 2 * DX, 9, [("Grappe %d" % c, "B", NOIR),
                            ("  (nœuds %d à %d)" % (b, b + 9), "R", NOIR)], 9)
    for j in range(4):                       # L2 -> L0
        P.fil(b + j, 2, b + j + 1, 0)
        P.fil(b + 5 + j, 2, b + 6 + j, 0)
    x4 = X + 4 * DX
    # 9 L2 -> 0 L0 (cablage de Duncan, 2026-12-20) : une seule chaine paire
    P.fil(b + 9, 2, b, 0, [(x4 + 8, -DY), (x4 + 8, -DY - 15),
                         (X - 15, -DY - 15), (X - 15, 0)])
    for j in range(5):                       # L3 -> L1 : verticales
        P.fil(b + j, 3, b + 5 + j, 1)
    for i in range(1, 5):                    # L3 -> L1 : diagonales
        P.fil(b + 5 + i, 3, b + i - 1, 1)
    P.fil(b + 5, 3, b + 4, 1, [(X - 3.5, -DY + 8), (X - 12, -DY + 8),
                            (X - 12, -DY - 11), (x4 + 11, -DY - 11),
                            (x4 + 11, -8), (x4 + 3.5, -8)])

# --- maitres, GDS, entrees utilisateur ---------------------------------
M = {1100: XC[0] + 4 * DX + 14, 1200: XC[1] + 4 * DX + 14,
     1300: XC[2] + 4 * DX + 14}
for n, x in M.items():
    P.noeud(x, YM, [str(n), "T805"], w=12, h=12, gris=0.85)
    P.attache(n, 2, x, YM - 6, "B")
P.attache(1100, 0, M[1100] - 6, YM, "G")
P.attache(1100, 3, M[1100] - 3.5, YM + 6, "H")
P.attache(1100, 1, M[1100] + 3.5, YM + 6, "H")
P.attache(1200, 1, M[1200] - 3.5, YM + 6, "H")
P.attache(1200, 0, M[1200], YM + 6, "H")
P.attache(1200, 3, M[1200] + 3.5, YM + 6, "H")
P.attache(1300, 1, M[1300] - 3.5, YM + 6, "H")
P.attache(1300, 3, M[1300] + 3.5, YM + 6, "H")
P.attache(1300, 0, M[1300] + 6, YM, "D")

xg = M[1200]
P.noeud(xg, YG, ["1400", "GDS-II"], w=26, h=12, gris=0.72)
P.attache(1400, 1, xg - 13, YG, "G")
P.attache(1400, 0, xg, YG - 6, "B")
P.attache(1400, 3, xg + 13, YG, "D")
P.attache(1400, 2, xg, YG + 6, "H")

xu1, xu2 = XC[0] + 38, M[1300] + 36
P.noeud(xu1, YM, ["USER1", "hôte 10000", "canal 64"], w=34, h=14, gris=0.95)
P.attache(10000, 0, xu1 + 17, YM, "D")
if not VAR_B:
    P.noeud(xu2, YM, ["USER2", "hôte 10002", "canal 65"], w=34, h=14,
            gris=0.95)
    P.attache(10002, 0, xu2 - 17, YM, "G")

P.fil(10000, 0, 1100, 0)
if not VAR_B:
    P.fil(10002, 0, 1300, 0)
P.fil(1100, 1, 1200, 1, [(M[1100] + 3.5, YM + 16), (M[1200] - 3.5, YM + 16)])
P.fil(1200, 3, 1300, 1, [(M[1200] + 3.5, YM + 16), (M[1300] - 3.5, YM + 16)])
P.fil(1100, 3, 1400, 1, [(M[1100] - 3.5, YG)])
P.fil(1200, 0, 1400, 0)
P.fil(1300, 3, 1400, 3, [(M[1300] + 3.5, YG)])
if VAR_B:
    P.fil(1300, 0, 1400, 2, [(M[1300] + 16, YM), (M[1300] + 16, YG + 14),
                             (xg, YG + 14)])
else:
    P.libre(1400, 2)
for c, n in enumerate((1100, 1200, 1300)):
    P.fil(10 * c + 4, 2, n, 2, [(M[n], 0)])

# --- noeuds 30 et 31 en pont -------------------------------------------
YP = -80.0
x30, x31 = XC[1] - 45, XC[2] + 20
for n, x in ((30, x30), (31, x31)):
    P.noeud(x, YP, [str(n)])
    P.attache(n, 0, x - S, YP, "G")
    P.attache(n, 2, x + S, YP, "D")
    P.attache(n, 3, x, YP + S, "H")
    P.attache(n, 1, x, YP - S, "B")
P.fil(5, 0, 30, 0, [(XC[0] - 9, -DY), (XC[0] - 9, YP)])
P.fil(15, 0, 30, 2, [(XC[1] - 9, -DY), (XC[1] - 9, YP)])
P.fil(25, 0, 31, 0, [(XC[2] - 9, -DY), (XC[2] - 9, YP)])
P.fil(30, 1, 31, 1, [(x30, YP - 12), (x31, YP - 12)])
P.libre(30, 3)
P.libre(31, 2)
P.libre(31, 3)
P.texte((x30 + x31) / 2, YP - 17,
        "nœuds 30 et 31 en pont entre les grappes, par les nœuds 5, 15 et 25 "
        "(libres aussi pour le son, le cache du WAD…)", 8)


P.verifie(dsc)

# --- titre et legende ---------------------------------------------------
if VAR_B:
    titre = ("MultiCluster-2 — topologie de DOOM3X10B.DSC : 3 grappes de 10, "
             "3 maîtres T805, GDS-II à 4 entrées")
else:
    titre = ("MultiCluster-2 — topologie de DOOM3X10.DSC : "
             "3 grappes de 10, 3 maîtres T805, GDS-II")
NOM = "DOOM3X10B.DSC" if VAR_B else "DOOM3X10.DSC"
P.texte(198, 103, [(titre, "B", NOIR)], 16)
leg = [
    [("Petits chiffres au bout des fils : numéro du lien physique (0 à 3) "
      "de la boîte d'à côté, comme dans %s." % NOM, "R", NOIR)],
    [("bleu", "B", BLEU), (" : liens 0 et 2 (niveau pair, 1er NCU)     ", "R", NOIR),
     ("rouge", "B", ROUGE), (" : liens 1 et 3 (niveau impair, 2e NCU), "
      "manuel NCM fig. 1.6.     Pointillés : lien libre.", "R", NOIR)],
    [("Toutes les liaisons sont paire-paire ou impaire-impaire : aucun lien "
      "n'est renuméroté, les numéros du fichier sont les liens physiques.",
      "R", NOIR)],
    [("Nœuds 0 à 31 : T800 25 MHz, 2 Mo (MTM-2).   1100, 1200, 1300 : T805.   "
      + ("1400 : GDS-II, ses 4 liens pris (1300 L0 → GDS L2 à la place "
         "d'USER2)." if VAR_B else "1400 : GDS-II (lien 2 libre)."),
      "R", NOIR)],
    [("Grappe : liens pairs en une seule chaîne 5-6-7-8-9-0-1-2-3-4 (L2 → L0, "
      "9 → 0 : câblage de Duncan) ; anneau de 10 par L3 → L1 : "
      "0-5-4-9-3-8-2-7-1-6-0.", "R", NOIR)],
    [("Un maître atteint toute sa grappe en 4 sauts au plus (2,7 en moyenne) "
      "et la GDS en 1 saut ; "
      + ("1300 est à 2 sauts d'USER1 ; " if VAR_B else
         "chaque entrée utilisateur est à 1 saut d'un maître ; ")
      + "un pont est à 3 sauts d'un maître.", "R", NOIR)],
    [("Liaisons entre maîtres et vers la GDS-II : ici par les NCU ; elles peuvent "
      "aussi être câblées en direct, HE10 à HE10 (Duncan), sans changer le "
      "fichier.", "R", NOIR)],
    [("Variante b (§18.35) : 1300 envoie à la GDS-II par 2 liens ; 1200 peut "
      "lui confier une partie de ses pixels par le lien de chaîne 1200 L3 → "
      "1300 L1, qui ne porte presque que les tics.   D'après DOOM3X10B.DSC "
      "du 2026-12-22 ; schéma du 2026-12-22.", "R", NOIR)]
    if VAR_B else
    [("USER1 et USER2 : 1er et 2e HE10 de StExE1 (ordre déduit, à confirmer)."
      "   D'après DOOM3X10.DSC du 2026-12-20 ; schéma du 2026-12-20.",
      "R", NOIR)],
]
P.legende(-2, -108, leg, 9, 5.2)

P.enregistre(sortie, "Topologie DOOM3X10B" if VAR_B else "Topologie DOOM3X10")
