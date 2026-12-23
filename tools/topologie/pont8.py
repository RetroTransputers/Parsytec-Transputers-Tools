#!/usr/bin/env python3
"""Schema de topologie de PONT8.DSC : chaine hote - 0 - 1 - ... - 8 dont
les 8 liaisons L2 -> L1 passent chacune par un pont entre le NCU pair et le
NCU impair (StExE4 <-> StExO4, canaux 88 a 95). PDF A4 paysage.
Credit : Damien Carlier.

    python3 -I -B pont8.py pont8.dsc pont8.pdf

Verifie que les fils dessines sont exactement les LINK du .dsc.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from topopdf import Schema, args, legende_couleurs, NOIR, VIOLET  # noqa: E402

dsc, sortie = args("pont8.py fichier.dsc sortie.pdf", 2)

S = 5.0
DX = 30.0
P = Schema(297, 210, 16.0, 120.0)      # A4 paysage

# --- hote et chaine ----------------------------------------------------------
xu = 0.0
P.noeud(xu, 28, ["USER1", "hôte 10000", "canal 64"], w=30, h=14, gris=0.95)
P.attache(10000, 0, xu, 21, "B")
for n in range(9):
    x = 20.0 + n * DX
    P.noeud(x, 0, [str(n)])
    # L0 haut, L1 gauche, L2 droite, L3 bas
    P.attache(n, 0, x, S, "H")
    P.attache(n, 1, x - S, 0, "G")
    P.attache(n, 2, x + S, 0, "D")
    P.attache(n, 3, x, -S, "B")

P.fil(10000, 0, 0, 0, [(xu, 12), (20.0, 12)])
for n in range(8):
    P.fil(n, 2, n + 1, 1, pont=True)
    xm = 20.0 + n * DX + DX / 2
    P.texte(xm, -4.5, [("pont %d:%d" % (88 + n, 88 + n), "R", VIOLET)], 6)
    P.texte(xm, -8.0, [("(%d:%d)" % (88 + n, 95 - n), "R", VIOLET)], 6)
P.libre(0, 1)
for n in range(9):
    P.libre(n, 3)
    if n:
        P.libre(n, 0)
P.libre(8, 2)

P.verifie(dsc)

# --- titre et legende --------------------------------------------------------
P.texte(132, 60, [("PONT8.DSC : essai des 8 ponts entre le NCU pair et le "
                   "NCU impair", "B", NOIR)], 14)
leg = legende_couleurs("pont8.dsc", pont=True) + [
    [("Chaque liaison va du lien 2 (pair) d'un nœud au lien 1 (impair) du "
      "suivant : elle ne peut passer que par un pont StExE4 ↔ StExO4.",
      "R", NOIR)],
    [("Sous chaque fil : le pont (canal du NCU pair : canal du NCU impair) "
      "avec -p 88-95 (câble droit) ; entre parenthèses, avec -p 88-95:95-88 "
      "(câble retourné).", "R", NOIR)],
    [("Essai : ncmcfg -n -x -p 88-95 pont8.dsc, l'envoi, puis -c (17 paires) ; "
      "puis pspy /r /pa /d pont8.dsc /e : 9/9 liaisons conformes.", "R", NOIR)],
    [("Si le nœud 0 trouve le nœud 8 sur son lien 2, le câble est retourné : "
      "renvoyer avec -p 88-95:95-88.", "R", NOIR)],
    [("Nœuds 0 à 8 : T800 25 MHz, 2 Mo (MTM-2).   Notes de DOOM §18.32, "
      "§18.33 ; README de ncmcfg, « ponts ».   Schéma du 2026-12-22.",
      "R", NOIR)],
]
P.legende(-6, -30, leg)

P.enregistre(sortie, "Topologie PONT8")
