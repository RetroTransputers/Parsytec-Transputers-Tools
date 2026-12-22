# DOOM3VPU : premier essai parallele de DOOM sur les 3 VPU T805 (1100, 1200,
# 1300), hote B004 sur USER1, sans aucun noeud de la grille.
#   etape 1 (sans GDS-II) : python3 gen_doom3vpu.py 1 > doom3vpu1.dsc
#   etape 2 (avec GDS-II) : python3 gen_doom3vpu.py 2 > doom3vpu2.dsc
#   etape 3 (2 + 1300 L0 - GDS L2) : python3 gen_doom3vpu.py 3 > doom3vpu3.dsc
# Les liaisons des VPU et de la GDS-II sont celles de doom3x10.dsc, sans les
# grappes ni USER2 : rien a recabler pour passer ensuite a DOOM3X10.
# L'etape 3 donne a 1300 un 2e lien vers la GDS-II (son L0, libre sans USER2,
# vers GDS L2) : les liaisons de doom3x10b.dsc.
# Voir notes de DOOM §18.34, §18.35. 2026-12-22.
import sys
etape = int(sys.argv[1]) if len(sys.argv) > 1 else 2
assert etape in (1, 2, 3), "usage : gen_doom3vpu.py 1|2|3"
HOST, M, GDS = 10000, [1100, 1200, 1300], 1400
links = []
def L(pa, la, pb, lb): links.append((pa, la, pb, lb))
L(HOST, 0, M[0], 0)                                   # USER1 -> 1100 L0
L(M[0], 1, M[1], 1); L(M[1], 3, M[2], 1)              # chaine des VPU
if etape >= 2:                                        # une entree GDS par VPU
    L(M[0], 3, GDS, 1); L(M[1], 0, GDS, 0); L(M[2], 3, GDS, 3)
if etape == 3:                                        # 2e entree GDS pour 1300
    L(M[2], 0, GDS, 2)
use = {}
for pa, la, pb, lb in links:
    for p, l in ((pa, la), (pb, lb)):
        if p == HOST: continue
        assert (p, l) not in use, (p, l); use[(p, l)] = 1
    if HOST not in (pa, pb): assert la % 2 == lb % 2, (pa, la, pb, lb)
procs = [HOST] + M + ([GDS] if etape >= 2 else [])
if etape == 1:
    out = ['DOOM, essai 1 : USER1 (10000) - 1100 - 1200 - 1300, sans GDS-II',
           'empreintes des bandes renvoyees a l hote ; liens exacts (-x) ; 2026-12-22']
elif etape == 2:
    out = ['DOOM, essai 2 : USER1 (10000) - 1100 - 1200 - 1300, GDS-II (1400)',
           'une entree GDS-II par VPU, comme doom3x10 ; liens exacts (-x) ; 2026-12-22']
else:
    out = ['DOOM, essai 3 : USER1 (10000) - 1100 - 1200 - 1300, GDS-II (1400), 1300 L0 - GDS L2',
           '4 entrees GDS-II, 2 pour 1300, comme doom3x10b ; liens exacts (-x) ; 2026-12-22']
out += ['PROCESSOR %d %d' % (i, p) for i, p in enumerate(procs)]
out += ['LINK %d %d, %d %d' % l for l in links]
sys.stdout.write('\r\n'.join(out) + '\r\n')
