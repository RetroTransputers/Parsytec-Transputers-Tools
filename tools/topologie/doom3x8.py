#!/usr/bin/env python3
"""Schema de topologie de DOOM3X8.DSC : 3 blocs de 8 noeuds, 3 maitres T805
en anneau, GDS-II ; hote sur le noeud 0. PDF A3 paysage.
Credit : Damien Carlier.

    python3 -I -B doom3x8.py doom3x8.dsc doom3x8.pdf

Verifie que les fils dessines sont exactement les LINK du .dsc.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from topopdf import Schema, args, legende_couleurs, NOIR  # noqa: E402

dsc, sortie = args("doom3x8.py fichier.dsc sortie.pdf", 2)

S = 5.0                     # demi-cote d'une boite de noeud
DX, DY = 20.0, 30.0
XC = [30.0, 150.0, 270.0]   # noeud 0 de chaque bloc
YM, YG = 40.0, 80.0         # rangee des maitres, de la GDS
P = Schema(420, 297, 14.0, 170.0)      # A3 paysage

# --- les trois blocs (bloc 1 de l'annexe 2 de Duncan) ----------------------
for c, X in enumerate(XC):
    b = 8 * c
    for j in range(4):
        x = X + j * DX
        P.noeud(x, 0, [str(b + j)])
        P.noeud(x, -DY, [str(b + 4 + j)])
        # rangee du haut : L0 gauche, L2 droite, L3 bas (centre), L1 bas droite
        P.attache(b + j, 0, x - S, 0, "G")
        P.attache(b + j, 2, x + S, 0, "D")
        P.attache(b + j, 3, x, -S, "B")
        P.attache(b + j, 1, x + 3.5, -S, "B")
        # rangee du bas : L0 gauche, L2 droite, L1 haut (centre), L3 haut gauche
        P.attache(b + 4 + j, 0, x - S, -DY, "G")
        P.attache(b + 4 + j, 2, x + S, -DY, "D")
        P.attache(b + 4 + j, 1, x, -DY + S, "H")
        P.attache(b + 4 + j, 3, x - 3.5, -DY + S, "H")
    P.texte(X + 1.5 * DX, 9, [("Bloc %d" % c, "B", NOIR),
                              ("  (nœuds %d à %d)" % (b, b + 7), "R", NOIR)], 9)
    for j in range(3):                       # chaines L2 -> L0
        P.fil(b + j, 2, b + j + 1, 0)
        P.fil(b + 4 + j, 2, b + 5 + j, 0)
    for j in range(4):                       # anneau L3 -> L1 : verticales
        P.fil(b + j, 3, b + 4 + j, 1)
    for i in range(1, 4):                    # anneau : diagonales 7-2, 6-1, 5-0
        P.fil(b + 4 + i, 3, b + i - 1, 1)
    x3 = X + 3 * DX                          # 4 L3 -> 3 L1, par le tour du bloc
    P.fil(b + 4, 3, b + 3, 1, [(X - 3.5, -DY + 8), (X - 10, -DY + 8),
                              (X - 10, -DY - 10), (x3 + 10, -DY - 10),
                              (x3 + 10, -8), (x3 + 3.5, -8)])

# --- maitres et GDS-II -------------------------------------------------------
M = {1100: XC[0] + 3 * DX + 14, 1200: XC[1] + 3 * DX + 14,
     1300: XC[2] + 3 * DX + 14}
for n, x in M.items():
    P.noeud(x, YM, [str(n), "T805"], w=12, h=12, gris=0.85)
    P.attache(n, 2, x, YM - 6, "B")
m0, m1, m2 = M[1100], M[1200], M[1300]
P.attache(1100, 3, m0 - 6, YM, "G")
P.attache(1100, 0, m0 - 3.5, YM + 6, "H")
P.attache(1100, 1, m0 + 3.5, YM + 6, "H")
P.attache(1200, 1, m1 - 3.5, YM + 6, "H")
P.attache(1200, 3, m1, YM + 6, "H")
P.attache(1200, 0, m1 + 3.5, YM + 6, "H")
P.attache(1300, 0, m2 - 3.5, YM + 6, "H")
P.attache(1300, 1, m2 + 3.5, YM + 6, "H")
P.attache(1300, 3, m2 + 6, YM, "D")

xg = m1
P.noeud(xg, YG, ["1400", "GDS-II"], w=30, h=12, gris=0.72)
P.attache(1400, 0, xg - 15, YG, "G")
P.attache(1400, 1, xg, YG - 6, "B")
P.attache(1400, 3, xg + 15, YG, "D")
P.attache(1400, 2, xg, YG + 6, "H")

xu = XC[0] + 8
P.noeud(xu, YM, ["USER1", "hôte 10000", "canal 64"], w=30, h=14, gris=0.95)
P.attache(10000, 0, xu - 10, YM - 7, "B")

P.fil(10000, 0, 0, 0, [(xu - 10, 12), (XC[0] - 14, 12), (XC[0] - 14, 0)])
for c, n in enumerate((1100, 1200, 1300)):        # bloc -> maitre
    P.fil(8 * c + 3, 2, n, 2, [(M[n], 0)])
P.fil(1100, 1, 1200, 1, [(m0 + 3.5, YM + 14), (m1 - 3.5, YM + 14)])
P.fil(1200, 0, 1300, 0, [(m1 + 3.5, YM + 14), (m2 - 3.5, YM + 14)])
P.fil(1300, 3, 1100, 3, [(m2 + 14, YM), (m2 + 14, YG + 18),
                         (m0 - 14, YG + 18), (m0 - 14, YM)])
P.fil(1100, 0, 1400, 0, [(m0 - 3.5, YG)])
P.fil(1200, 3, 1400, 1)
P.fil(1300, 1, 1400, 3, [(m2 + 3.5, YG)])
P.libre(1400, 2)

# --- liaisons entre blocs (sous les blocs) -----------------------------------
X0, X1, X2 = XC
P.fil(4, 0, 8, 0, [(X0 - 14, -DY), (X0 - 14, -50), (X1 - 14, -50),
                   (X1 - 14, 0)])
P.fil(12, 0, 16, 0, [(X1 - 18, -DY), (X1 - 18, -55), (X2 - 14, -55),
                     (X2 - 14, 0)])
P.fil(20, 0, 7, 2, [(X2 - 18, -DY), (X2 - 18, -60), (X0 + 3 * DX + 14, -60),
                    (X0 + 3 * DX + 14, -DY)])
P.fil(15, 2, 23, 2, [(X1 + 3 * DX + 14, -DY), (X1 + 3 * DX + 14, -65),
                     (X2 + 3 * DX + 14, -65), (X2 + 3 * DX + 14, -DY)])
P.texte(X1 + 1.5 * DX, -70, "liaisons entre blocs : 4-8, 12-16, 20-7 "
        "(anneau des blocs) et 15-23 (secours)", 8)

P.verifie(dsc)

# --- titre et legende --------------------------------------------------------
titre = ("MultiCluster-2 — topologie de DOOM3X8.DSC : "
         "3 blocs de 8, 3 maîtres T805, GDS-II")
P.texte(196, 108, [(titre, "B", NOIR)], 16)
leg = legende_couleurs("doom3x8.dsc") + [
    [("Toutes les liaisons sont paire-paire ou impaire-impaire : aucun lien "
      "n'est renuméroté (-x), les numéros du fichier sont les liens physiques.",
      "R", NOIR)],
    [("Nœuds 0 à 23 : T800 25 MHz, 2 Mo (MTM-2) ; 24 à 31 libres.   "
      "1100, 1200, 1300 : T805.   1400 : GDS-II (lien 2 libre).", "R", NOIR)],
    [("Bloc (annexe 2 de Duncan, bloc 1) : chaînes 0-1-2-3 et 4-5-6-7 par "
      "L2 → L0 ; anneau de 8 par L3 → L1 : 0-4-3-7-2-6-1-5-0.", "R", NOIR)],
    [("Chaque bloc rejoint son maître par son nœud 3 (L2 des deux côtés) ; "
      "maîtres en anneau ; chaque maître a son lien vers la GDS-II.",
      "R", NOIR)],
    [("Un maître atteint son bloc en 3 sauts au plus (2,4 en moyenne) et la "
      "GDS en 1 saut ; l'hôte est à 4 sauts de 1100, 5 de 1200 et 1300.",
      "R", NOIR)],
    [("Notes de DOOM §18.24.   D'après doom3x8.dsc du 2026-12-16 ; "
      "schéma du 2026-12-22.", "R", NOIR)],
]
P.legende(-2, -88, leg, 9, 5.2)

P.enregistre(sortie, "Topologie DOOM3X8")
