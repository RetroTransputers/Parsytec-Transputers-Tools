# topologie : schémas des fichiers `.dsc`

*English version: [README.md](README.md)*

Dessine la topologie d'un fichier `.dsc` de `ncmcfg` dans le style des schémas INMOS : une boîte par processeur, un fil par liaison, et le numéro du lien physique au bout de chaque fil. Chaque exemple de [`tools/ncmcfg/exemples`](../ncmcfg/exemples) a son schéma en PNG à côté de lui, sous le même nom (`doom3x10.dsc` → `doom3x10.png`).

| Exemple | Schéma |
|---|---|
| `doom3x8.dsc` : 3 blocs de 8, 3 maîtres T805, GDS-II | [`doom3x8.png`](../ncmcfg/exemples/doom3x8.png) |
| `doom3x10.dsc` : 3 grappes de 10, 3 maîtres T805 entre USER1 et USER2, GDS-II, nœuds 30-31 en pont | [`doom3x10.png`](../ncmcfg/exemples/doom3x10.png) |
| `doom3x10b.dsc` : le même sans USER2 ; 1300 L0 va au lien 2 de la GDS-II, qui a ainsi 4 entrées | [`doom3x10b.png`](../ncmcfg/exemples/doom3x10b.png) |
| `doom3vpu1.dsc` : les 3 VPU seules depuis la B004, sans GDS-II | [`doom3vpu1.png`](../ncmcfg/exemples/doom3vpu1.png) |
| `doom3vpu2.dsc` : les mêmes, avec la GDS-II | [`doom3vpu2.png`](../ncmcfg/exemples/doom3vpu2.png) |
| `doom3vpu3.dsc` : l'essai 2, plus 1300 L0 vers le lien 2 de la GDS-II (les liaisons de `doom3x10b.dsc`) | [`doom3vpu3.png`](../ncmcfg/exemples/doom3vpu3.png) |
| `pont8.dsc` : chaîne de 9 nœuds par les 8 ponts entre NCU | [`pont8.png`](../ncmcfg/exemples/pont8.png) |

## Couleurs

- **bleu** : liens 0 et 2, commutés par le NCU pair ;
- **rouge** : liens 1 et 3, commutés par le NCU impair ;
- **violet** : liaison pair - impair, qui ne passe que par un pont entre NCU (`ncmcfg -p`) ;
- **gris pointillé** : lien libre.

## Utilisation

```bash
make -C tools/topologie check     # dessine chaque schéma en PDF (build/topologie/) et le vérifie
make -C tools/topologie schemas   # regénère les PNG à côté des .dsc (pdftoppm, paquet poppler-utils)
```

Chaque script prend le `.dsc` et le PDF à écrire, par exemple `python3 -I -B doom3x10.py doom3x10.dsc doom3x10.pdf` (`doom3vpu.py` prend d'abord le numéro de l'essai, 1, 2 ou 3 ; `doom3x10.py` prend d'abord `b` pour la variante `doom3x10b.dsc`). **Le script vérifie que les fils dessinés sont exactement les `LINK` du fichier** et s'arrête sur un écart (« ecart avec le .dsc »). Un schéma ne peut donc pas diverger de son fichier sans que `make check` échoue. `make check` vérifie aussi que chaque `.dsc` de `exemples/` a son PNG.

La disposition est faite à la main, un script par schéma ; `topopdf.py` fournit le reste (boîtes, fils, légende, PDF). Pour un nouvel exemple : partir du script le plus proche, l'ajouter au `Makefile`, puis `make schemas`.

Bibliothèque standard Python seulement, polices DejaVu Sans (paquet `fonts-dejavu-core`), incorporées au PDF.

## Licence

MIT, mêmes termes que [`tools/ncmcfg/LICENSE`](../ncmcfg/LICENSE). Le code des polices de `topopdf.py` vient de `mdpdf.py` (dépôt doom-transputer, licence MIT).
