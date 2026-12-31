#!/usr/bin/env python3
"""Schema de topologie de DOOM3VPU (premier essai parallele de DOOM sur les
3 VPU T805, depuis la B004), en PDF A4 paysage.
Etape 1 : sans GDS-II ; etape 2 : avec GDS-II ; etape 3 : 2 + 1300 L0 - GDS L2.
Credit : Damien Carlier.

    python3 -I -B doom3vpu.py 1 doom3vpu1.dsc doom3vpu1.pdf
    python3 -I -B doom3vpu.py 2 doom3vpu2.dsc doom3vpu2.pdf
    python3 -I -B doom3vpu.py 3 doom3vpu3.dsc doom3vpu3.pdf

Verifie que les fils dessines sont exactement les LINK du .dsc.
Le PC, la B004 et ConfigIn sont dessines en plus (hors du .dsc).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from topopdf import Schema, args, legende_couleurs, NOIR, BLEU, GRIS  # noqa: E402

etape, dsc, sortie = args("doom3vpu.py 1|2|3 fichier.dsc sortie.pdf", 3)
if etape not in ("1", "2", "3"):
    sys.exit("usage : doom3vpu.py 1|2|3 fichier.dsc sortie.pdf")
ETAPE = int(etape)
GDS = ETAPE >= 2
DEUX = ETAPE == 3       # 2e entree GDS-II pour 1300 (son L0, vers GDS L2)

P = Schema(297, 210, 14.0, 118.0)      # A4 paysage

# --- les 3 VPU -----------------------------------------------------------
YM, YG = 0.0, 40.0
M = {1100: 120.0, 1200: 175.0, 1300: 230.0}
for n, x in M.items():
    P.noeud(x, YM, [str(n), "VPU", "T805-30"], w=13, h=14, gris=0.85)
    P.attache(n, 2, x, YM - 7, "B")
P.attache(1100, 0, M[1100] - 6.5, YM, "G")
P.attache(1100, 3, M[1100] - 3.5, YM + 7, "H")
P.attache(1100, 1, M[1100] + 3.5, YM + 7, "H")
P.attache(1200, 1, M[1200] - 3.5, YM + 7, "H")
P.attache(1200, 0, M[1200], YM + 7, "H")
P.attache(1200, 3, M[1200] + 3.5, YM + 7, "H")
P.attache(1300, 1, M[1300] - 3.5, YM + 7, "H")
P.attache(1300, 3, M[1300] + 3.5, YM + 7, "H")
P.attache(1300, 0, M[1300] + 6.5, YM, "D")

# --- USER1, B004, PC, ConfigIn (seule la liaison USER1 - 1100 est au .dsc)
xu = 70.0
P.noeud(xu, YM, ["USER1", "hôte 10000", "canal 64"], w=30, h=14, gris=0.95)
P.attache(10000, 0, xu + 15, YM, "D")
xb = 22.0
P.noeud(xb, YM, ["B004", "T800-20, 2 Mo", "racine Helios"], w=30, h=14, gris=0.95)
P.noeud(xb, YM + 30, ["PC (DOS)", "serveur Helios"], w=30, h=12, gris=1.0)
P.poly([(xb, YM + 7), (xb, YM + 24)], NOIR)
P.texte(xb + 2, YM + 15, [("C012 → lien 0", "R", NOIR)], 6, centre=False)
P.poly([(xb + 15, YM), (xu - 15, YM)], BLEU, wd=1.2)
P.texte((xb + xu) / 2, YM + 1.5, [("lien 1 ou 2", "R", NOIR)], 6)
P.texte((xb + xu) / 2, YM - 4.0, [("convertisseur", "R", GRIS)], 6)
P.texte((xb + xu) / 2, YM - 7.0, [("UniLink + reset", "R", GRIS)], 6)
P.noeud(xb, YM - 30, ["ConfigIn", "du NCM"], w=30, h=12, gris=1.0)
P.poly([(xb, YM - 7), (xb, YM - 24)], GRIS, pointille=True)
P.texte(xb + 2, YM - 15, [("lien 3 : ncmcfg -l 3", "R", GRIS)], 6, centre=False)

P.fil(10000, 0, 1100, 0)
P.fil(1100, 1, 1200, 1, [(M[1100] + 3.5, YM + 18), (M[1200] - 3.5, YM + 18)])
P.fil(1200, 3, 1300, 1, [(M[1200] + 3.5, YM + 18), (M[1300] - 3.5, YM + 18)])

# --- GDS-II (etape 2) ----------------------------------------------------
NOTE_GR = "(grappe dans DOOM3X10)"
if GDS:
    xg = M[1200]
    P.noeud(xg, YG, ["1400", "GDS-II"], w=26, h=12, gris=0.72)
    P.attache(1400, 1, xg - 13, YG, "G")
    P.attache(1400, 0, xg, YG - 6, "B")
    P.attache(1400, 3, xg + 13, YG, "D")
    P.attache(1400, 2, xg, YG + 6, "H")
    P.fil(1100, 3, 1400, 1, [(M[1100] - 3.5, YG)])
    P.fil(1200, 0, 1400, 0)
    P.fil(1300, 3, 1400, 3, [(M[1300] + 3.5, YG)])
    if DEUX:
        P.fil(1300, 0, 1400, 2, [(M[1300] + 16, YM), (M[1300] + 16, YG + 14),
                                 (xg, YG + 14)])
    else:
        P.libre(1400, 2)
else:
    P.libre(1100, 3)
    P.libre(1200, 0)
    P.libre(1300, 3)
for n in M:
    P.libre(n, 2, note=NOTE_GR)
if not DEUX:
    P.libre(1300, 0, note="(USER2)")


P.verifie(dsc)

# --- titre et legende ---------------------------------------------------
if DEUX:
    titre = ("DOOM3VPU, essai 3 : comme l'essai 2, et 1300 a "
             "un 2e lien vers la GDS-II")
elif GDS:
    titre = ("DOOM3VPU, essai 2 : les 3 VPU T805 rendent "
             "chacune une bande vers la GDS-II")
else:
    titre = ("DOOM3VPU, essai 1 : les 3 VPU T805 rendent, "
             "sans GDS-II (empreintes vers le PC)")
P.texte(134, 72, [(titre, "B", NOIR)], 14)
leg = legende_couleurs("doom3vpu%d.dsc" % ETAPE) + [
    [("Chaque VPU fait tourner tout le jeu et ne dessine que sa bande "
      "(environ 107 colonnes sur 320). 1100 reçoit les tics de l'hôte "
      "et les relaie à 1200, puis 1300.", "R", NOIR)],
]
if DEUX:
    leg += [
        [("Chaque VPU envoie sa bande à la GDS-II par son propre lien ; "
          "1300 en a 2 (L3 et L0, à la place d'USER2) : les 4 entrées de "
          "la GDS-II sont prises.", "R", NOIR)],
        [("Avec 3 VPU seules, le calcul limite et ce 2e lien ne fait rien "
          "gagner ; il sert dans DOOM3X10B, où chaque lien vers la GDS-II "
          "porte les pixels de toute une grappe (§18.35).", "R", NOIR)],
        [("Liaisons identiques à celles des cartes spéciales de DOOM3X10B.DSC : "
          "pour passer aux 30 nœuds, on ajoute seulement les grappes sur "
          "les liens 2.", "R", NOIR)],
    ]
elif GDS:
    leg += [
        [("Chaque VPU envoie sa bande à la GDS-II par son propre lien "
          "(environ 43 Ko par image) ; la GDS-II assemble les 3 bandes "
          "et affiche en 640 × 480.", "R", NOIR)],
        [("Liaisons identiques à celles des cartes spéciales de DOOM3X10.DSC : "
          "pour passer aux 30 nœuds, on ajoute les grappes sur les liens 2 "
          "et USER2 sur 1300 L0.", "R", NOIR)],
    ]
else:
    leg += [
        [("Chaque VPU renvoie l'empreinte (CRC) de sa bande à chaque image, "
          "par la chaîne, jusqu'au PC ; on la compare à -framelog du "
          "rendu de référence sur PC.", "R", NOIR)],
        [("L'essai 2 ajoute seulement la GDS-II et ses 3 liaisons, sans "
          "toucher aux liaisons ci-dessus.", "R", NOIR)],
    ]
leg += [
    [("Hors du .dsc : le PC, la B004 et ConfigIn. Le lien de la B004 vers "
      "USER1 (1 ou 2) est à choisir ; le lien 3 reste sur ConfigIn "
      "(ncmcfg -l 3, §18.16).", "R", NOIR)],
    [("Liaisons entre VPU et vers la GDS-II : par les NCU, ou en direct "
      "HE10 à HE10 (liens et resets croisés, §18.31).   "
      "D'après doom3vpu%d.dsc ; schéma du 2026-12-22." % ETAPE, "R", NOIR)],
]
P.legende(-6, -48, leg)

P.enregistre(sortie, "Topologie DOOM3VPU, essai %d" % ETAPE)
