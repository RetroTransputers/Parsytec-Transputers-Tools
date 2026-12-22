# MultiCluster-2/32 : correspondances transputers, nœuds, canaux NCU et connecteurs

Résumé pour le MC2/32 à reconfiguration complète (2 NCU, NCM 3.0), document du 2026-12-22. Il rassemble les manuels Parsytec, les relevés de Duncan et la table de `ncmcfg` (`tools/ncmcfg/chan.c`), qui est celle que `ncmcfg` envoie au NCM. Chaque valeur porte sa source ; **déduit** et **à vérifier** marquent ce qui n'a pas été vu sur la machine.

## 1. Les règles

- **Deux NCU, une par parité de lien** (manuel MC2 §4.2, fig. 4.2 ; manuel NCM p. 16, 128) :
  - liens **0 et 2** de chaque processeur → **NCU 0**, niveau pair (« even level ») ;
  - liens **1 et 3** → **NCU 1**, niveau impair (« odd level »).
  - Le NCM ne peut relier qu'un canal pair à un canal pair, ou impair à impair. Une liaison pair - impair demande un pont entre NCU (`ncmcfg -p`) ou un câble direct.
- **96 canaux par NCU** (manuel MC2 §4.2) :
  - canaux **0 à 63** : les 32 nœuds de la grille, 2 liens par nœud et par NCU. Ils passent par le **fond de panier** (« main link backplane ») : aucun câble à brancher ;
  - canaux **64 à 95** : les liens vers l'extérieur. Ils sortent sur **8 prises StEx de 64 broches** au dos du fond de panier (StExE1-E4 pour le NCU 0, StExO1-O4 pour le NCU 1), 8 UniLinks par prise.
- **Une prise StEx → un répartiteur** (« link assembly connector plane ») : une nappe de 64 conducteurs, séparée en 8 prises UniLink HE10, numérotées L0 à L7 (manuel MC2 §4.3, fig. 4.5). Prise Lk = canal 64 + k, 72 + k, 80 + k ou 88 + k selon la prise StEx.
- Chaque NCU a deux cartes C004 : une pour les liens, une pour les resets. Une connexion relie toujours le lien **et** le reset (Duncan, §18.23 des notes).

## 2. Les 32 nœuds de la grille : fond de panier, canaux 0 à 63

Nœuds 0 à 31 : T800 25 MHz, 2 Mo, sur des cartes MTM-2 (2 transputers par carte). Colonne « Nom » : T00-T31, comme dans les documents de Duncan. Tous les liens passent par le fond de panier ; rien à câbler.

Formule (notes §17.3) : canal = 16 × (n mod 4) + g(n div 4) + 2 × (lien div 2), avec g = 0, 1, 4, 5, 8, 9, 12, 13. Le même numéro de canal sert sur les deux NCU : le lien 0 et le lien 1 d'un nœud ont le même numéro, l'un sur le NCU 0, l'autre sur le NCU 1.

| N° | Nom | L0 : NCU 0 | L1 : NCU 1 | L2 : NCU 0 | L3 : NCU 1 | Source |
|---|---|---|---|---|---|---|
| 0 | T00 | 0 | 0 | 2 | 2 | lu (fig. 4.2) |
| 1 | T01 | 16 | 16 | 18 | 18 | lu (fig. 4.2) |
| 2 | T02 | 32 | 32 | 34 | 34 | lu (fig. 4.2) |
| 3 | T03 | 48 | 48 | 50 | 50 | lu (fig. 4.2) |
| 4 | T04 | 1 | 1 | 3 | 3 | déduit |
| 5 | T05 | 17 | 17 | 19 | 19 | déduit |
| 6 | T06 | 33 | 33 | 35 | 35 | déduit |
| 7 | T07 | 49 | 49 | 51 | 51 | déduit |
| 8 | T08 | 4 | 4 | 6 | 6 | déduit |
| 9 | T09 | 20 | 20 | 22 | 22 | déduit |
| 10 | T10 | 36 | 36 | 38 | 38 | déduit |
| 11 | T11 | 52 | 52 | 54 | 54 | déduit |
| 12 | T12 | 5 | 5 | 7 | 7 | déduit |
| 13 | T13 | 21 | 21 | 23 | 23 | déduit |
| 14 | T14 | 37 | 37 | 39 | 39 | déduit |
| 15 | T15 | 53 | 53 | 55 | 55 | déduit |
| 16 | T16 | 8 | 8 | 10 | 10 | déduit |
| 17 | T17 | 24 | 24 | 26 | 26 | déduit |
| 18 | T18 | 40 | 40 | 42 | 42 | déduit |
| 19 | T19 | 56 | 56 | 58 | 58 | déduit |
| 20 | T20 | 9 | 9 | 11 | 11 | déduit |
| 21 | T21 | 25 | 25 | 27 | 27 | déduit |
| 22 | T22 | 41 | 41 | 43 | 43 | déduit |
| 23 | T23 | 57 | 57 | 59 | 59 | déduit |
| 24 | T24 | 12 | 12 | 14 | 14 | déduit |
| 25 | T25 | 28 | 28 | 30 | 30 | déduit |
| 26 | T26 | 44 | 44 | 46 | 46 | déduit |
| 27 | T27 | 60 | 60 | 62 | 62 | déduit |
| 28 | T28 | 13 | 13 | 15 | 15 | lu (fig. 4.2) |
| 29 | T29 | 29 | 29 | 31 | 31 | lu (fig. 4.2) |
| 30 | T30 | 45 | 45 | 47 | 47 | lu (fig. 4.2) |
| 31 | T31 | 61 | 61 | 63 | 63 | lu (fig. 4.2) |

**Lu sur la fig. 4.2** du manuel MC2 (p. 47 du PDF) : nœuds 0 à 3 et 28 à 31. **Déduit** : les nœuds 4 à 27, par la règle des écarts (+1, +3 en alternance). **Pas encore vérifié sur la machine.** Les pages du moniteur du NCM (essai `SPECIAL.DSC`, §18.23) montrent seulement que le NCM a commuté les canaux envoyés par `ncmcfg` ; elles ne disent pas quel transputer est au bout. Un essai de communication (`pspy /r /pa /d` sur un `.dsc`) le dira.

**Place des cartes dans le châssis : à vérifier.** La formule suppose « nœud = 4 × emplacement + processeur », mais la fig. D.3 du manuel NCM (p. 189) range les processeurs par colonnes de 2 (k et k + 8). Cela ne change pas les canaux, seulement l'endroit où se trouve physiquement le nœud n.

## 3. Les canaux 64 à 95 : prises StEx et répartiteurs

| N° | NCU 0 : prise | NCU 0 : usage | NCU 1 : prise | NCU 1 : usage |
|---|---|---|---|---|
| 64 | StExE1 L0 | USER1 (entrée utilisateur) | StExO1 L0 | libre |
| 65 | StExE1 L1 | USER2 (entrée utilisateur) | StExO1 L1 | libre |
| 66 | StExE1 L2 | USER3 (entrée utilisateur) | StExO1 L2 | libre |
| 67 | StExE1 L3 | USER4 (entrée utilisateur) | StExO1 L3 | libre |
| 68 | StExE1 L4 | USER5 (entrée utilisateur) | StExO1 L4 | libre |
| 69 | StExE1 L5 | USER6 (entrée utilisateur) | StExO1 L5 | libre |
| 70 | StExE1 L6 | USER7 (entrée utilisateur) | StExO1 L6 | libre |
| 71 | StExE1 L7 | USER8 (entrée utilisateur) | StExO1 L7 | libre |
| 72 | StExE3 L0 | 1100 L0 | StExO3 L0 | 1100 L1 |
| 73 | StExE3 L1 | 1100 L2 | StExO3 L1 | 1100 L3 |
| 74 | StExE3 L2 | 1200 L0 | StExO3 L2 | 1200 L1 |
| 75 | StExE3 L3 | 1200 L2 | StExO3 L3 | 1200 L3 |
| 76 | StExE3 L4 | 1300 L0 | StExO3 L4 | 1300 L1 |
| 77 | StExE3 L5 | 1300 L2 | StExO3 L5 | 1300 L3 |
| 78 | StExE3 L6 | 1400 L0 | StExO3 L6 | 1400 L1 |
| 79 | StExE3 L7 | 1400 L2 | StExO3 L7 | 1400 L3 |
| 80 | StExE2 L0 | 1500 L0 | StExO2 L0 | 1500 L1 |
| 81 | StExE2 L1 | 1500 L2 | StExO2 L1 | 1500 L3 |
| 82 | StExE2 L2 | 1600 L0 | StExO2 L2 | 1600 L1 |
| 83 | StExE2 L3 | 1600 L2 | StExO2 L3 | 1600 L3 |
| 84 | StExE2 L4 | 1700 L0 | StExO2 L4 | 1700 L1 |
| 85 | StExE2 L5 | 1700 L2 | StExO2 L5 | 1700 L3 |
| 86 | StExE2 L6 | 1800 L0 | StExO2 L6 | 1800 L1 |
| 87 | StExE2 L7 | 1800 L2 | StExO2 L7 | 1800 L3 |
| 88 | StExE4 L0 | libre (ponts, §18.33) | StExO4 L0 | libre (ponts, §18.33) |
| 89 | StExE4 L1 | libre (ponts, §18.33) | StExO4 L1 | libre (ponts, §18.33) |
| 90 | StExE4 L2 | libre (ponts, §18.33) | StExO4 L2 | libre (ponts, §18.33) |
| 91 | StExE4 L3 | libre (ponts, §18.33) | StExO4 L3 | libre (ponts, §18.33) |
| 92 | StExE4 L4 | libre (ponts, §18.33) | StExO4 L4 | libre (ponts, §18.33) |
| 93 | StExE4 L5 | libre (ponts, §18.33) | StExO4 L5 | libre (ponts, §18.33) |
| 94 | StExE4 L6 | libre (ponts, §18.33) | StExO4 L6 | libre (ponts, §18.33) |
| 95 | StExE4 L7 | libre (ponts, §18.33) | StExO4 L7 | libre (ponts, §18.33) |

**Répartiteurs présents chez Duncan** (§18.5, 2026-12-16) : il y en a 4, sans place pour un 5e :

| Prise | Position du répartiteur | Canaux | Usage |
|---|---|---|---|
| StExE1 | haut droit | NCU 0, 64-71 | entrées utilisateur USER1-8 (panneau arrière, câbles LNK-10) |
| StExE3 | bas droit | NCU 0, 72-79 | liens 0 et 2 des cartes spéciales 1100-1400 |
| StExO1 | haut gauche | NCU 1, 64-71 | aucun usage connu (le NCM n'y met pas d'utilisateur, p. 133) |
| StExO3 | bas gauche | NCU 1, 72-79 | liens 1 et 3 des cartes spéciales 1100-1400 |
| StExE2, StExO2 | pas de répartiteur | 80-87 | cartes spéciales 1500-1800 (non sorties) |
| StExE4, StExO4 | pas de répartiteur | 88-95 | libres ; ponts entre NCU prévus (câble StEx croisé, §18.33) |

**Ordre des HE10 :** la fig. 4.5 (manuel MC2, p. 51) donne pour StExE1 et StExE3 : prise L0 = canal 64 (resp. 72), … L7 = canal 71 (resp. 79). Pour StExO1 et StExO3, même ordre **déduit** (la fig. 4.6 décrit le câblage d'un modèle 16). Les étiquettes L0-L7 des répartiteurs de Duncan sont **à vérifier** sur la machine.

## 4. Les cartes spéciales : canaux 72 à 79, par StExE3 et StExO3

Table du manuel NCM (p. 128) : le processeur spécial 1100 + 100 k a ses liens 0 et 2 sur les canaux 72 + 2k et 73 + 2k du NCU 0, ses liens 1 et 3 sur les mêmes numéros du NCU 1.

| N° logique | Carte (choix de DOOM3X10) | Processeur | L0 | L1 | L2 | L3 |
|---|---|---|---|---|---|---|
| 1100 | T32, TIP-VPU (Upper 0) | T805 30 MHz, 4 Mo | 0:72, StExE3 L0 | 1:72, StExO3 L0 | 0:73, StExE3 L1 | 1:73, StExO3 L1 |
| 1200 | T33, TIP-VPU (Lower 0) | T805 30 MHz, 4 Mo | 0:74, StExE3 L2 | 1:74, StExO3 L2 | 0:75, StExE3 L3 | 1:75, StExO3 L3 |
| 1300 | T34, TIP-VPU (Lower 1) | T805 30 MHz, 4 Mo | 0:76, StExE3 L4 | 1:76, StExO3 L4 | 0:77, StExE3 L5 | 1:77, StExO3 L5 |
| 1400 | GDS-II (Upper 1) | T800 + G300 | 0:78, StExE3 L6 | 1:78, StExO3 L6 | 0:79, StExE3 L7 | 1:79, StExO3 L7 |
| 1500-1800 | (absentes) | | 0:80-87, StExE2 | 1:80-87, StExO2 | | |

(NCU:canal, puis prise HE10.)

- **Le numéro logique d'une carte dépend de son câblage :** c'est le HE10 sur lequel arrive sa nappe qui décide. Les numéros ci-dessus sont ceux choisis pour `doom3x8.dsc` et `doom3x10.dsc` (§18.24) ; il faut que les nappes suivent ce tableau.
- **À vérifier sur la machine :** que les nappes de 1100 à 1400 arrivent vraiment sur ces HE10. L'essai `SPECIAL.DSC` (§18.23) montre seulement que le NCM a commuté les canaux 74 et 75 demandés pour 1200 ; un essai de communication (`pspy /d`) le dira.
- **Câblage direct possible** (Duncan, §18.31) : les liens des cartes spéciales peuvent aussi être reliés HE10 à HE10, sans passer par le NCM. La parité ne compte plus ; il faut croiser liens et resets.
- **TIP-VPU :** les 2 liens du T400 (processeur de contrôle) sortent de la carte mais ne sont câblés nulle part (§18.28).

## 5. Hors des canaux du NCM

| Liaison | Par où | Source |
|---|---|---|
| ConfigIn (configuration du NCM par `ncmcfg -l 3`, B004 lien 3) | chaîne de configuration CEL0 - CEL1 - COL0 - COL1, prises à 10 broches au dos du fond de panier | manuel MC2 §4.2.1.2 |
| Sortie vidéo de la GDS-II | « lien 6 » du fond de panier, vers les BNC | manuel GDS-II §9.4.1 (notes §16) |
| Hôte B004 / B008 → USER1 | lien de la carte hôte → convertisseur INMOS ↔ UniLink → prise USER1 (canal 64 du NCU 0), avec le reset | notes §18.11.3, §18.23 |

## 6. Sources

- « MultiCluster-2 Installation, expansion and maintenance », rév. 1.1, mai 1990 : §4.2, fig. 4.2 (p. 47 du PDF), fig. 4.4, table 4.1, fig. 4.5 et 4.6.
- « Network Configuration Manager » (NCM 3.0) : p. 16, 128 (processeurs spéciaux), 133 (entrées utilisateur), fig. D.3 p. 189.
- Notes du portage de DOOM (dépôt doom-transputer) : §17.3, §18.3, §18.5, §18.23, §18.24, §18.28, §18.31, §18.33.
- `tools/ncmcfg/chan.c` (dépôt Parsytec-Transputers-Tools) : la table que `ncmcfg` envoie au NCM.
