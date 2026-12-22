# Parsytec-Transputers-Tools
Tools Parsytec Transputer Hardware (Multicluster 2...)

*English version: [README.md](README.md)*

Outils pour les machines Parsytec à transputers (MultiCluster-2, gestionnaire de réseau NCM, carte GDS-II), écrits pour un MultiCluster-2/32 sous Helios 1.31 avec une carte hôte B004 ou B008 dans un PC sous DOS. Ils sont nés du portage de DOOM sur ce MC2 ([doom-transputer](https://github.com/cdeletre/doom-transputer)) et vivent maintenant ici.

## Contenu

| Dossier | Outil |
|---|---|
| [`tools/ncmcfg`](tools/ncmcfg/LISEZMOI.md) | `ncmcfg` : configure le réseau du MC2/32 par le lien Config In du NCM, depuis un fichier `.dsc` (DOS, Windows, Helios). Vérifie (`-c`) et relit (`-r`) la configuration, gère les ponts entre NCU (`-p`). `dsc2rm` : du `.dsc` à la carte de ressources Helios (`.rm`). |
| [`tools/pspy`](tools/pspy/LISEZMOI.md) | `pspy` : l'`ispy` / `mtest` d'INMOS (version de philpem) pour DOS, avec un mode Parsytec (`/pa`) qui remet à zéro les nœuds du MC2. Compare le réseau trouvé avec un `.dsc` (`/d`) et teste une plage d'adresses (`/t`). |
| [`tools/g300mire`](tools/g300mire/LISEZMOI.md) | Mire de test du G300 de la GDS-II (640×480, 8 bits) et mesure de la fréquence de VSYNC. |
| [`tools/topologie`](tools/topologie/LISEZMOI.md) | Schémas des exemples `.dsc` de `ncmcfg`, en PNG à côté de chaque fichier ; chaque schéma est vérifié contre les `LINK` de son fichier. |
| [`tools/helios-rm`](tools/helios-rm) | Carte de ressources Helios de test pour le MC2 depuis une B008. |
| [`tools/tdis`](tools/tdis/LISEZMOI.md) | Désassembleur transputer minimal (`tdis.py`) et annotation des appels de bibliothèque Helios (`hannot.py`). |
| [`docs`](docs) | Correspondances transputers, nœuds, canaux des NCU et prises StEx / HE10 (`correspondances-MC2.md`, aussi en PDF) ; démarrage du NCM et configuration du réseau (`MC2-boot-config.md`), manuel des outils Parsytec sous Helios 1.31, convertisseur INMOS ↔ UniLink. |

Chaque outil a son LISEZMOI (en français) et son README (en anglais) : options, essais conseillés, points non vérifiés sur le vrai matériel.

## Construire et tester

Sous Linux, avec `gcc`. Les exécutables DOS et Windows demandent OpenWatcom (`wcl`, `wcl386`).

```bash
make check          # tout
make check-ncmcfg   # ncmcfg et dsc2rm : tests, faux NCM, syntaxe Helios, exe DOS / Windows
make check-pspy     # pspy : tests sur un faux MC2, exe DOS
make check-mire     # mire G300 sur un G300 simulé
make check-topo     # schémas des exemples .dsc, vérifiés contre leurs fichiers
```

Les exécutables sont rangés dans `build/ncmcfg/` et `build/pspy/`. La version Helios de `ncmcfg` et la mire se compilent sous Helios (voir leur LISEZMOI).

## Notes de référence

Les sources et les commentaires renvoient souvent à des « notes §17… » ou « notes §18… ». Ce sont les notes du portage de DOOM (`docs/DOOM-transputer-port-notes.md` du dépôt doom-transputer) : faits matériels, pages des manuels Parsytec et INMOS, essais sur la machine. Elles restent dans ce dépôt-là (branche `main`). Chaque LISEZMOI donne aussi ses sources directes (pages des manuels).

## Licences

- `tools/ncmcfg`, `tools/g300mire` : licence MIT, fichier `LICENSE` de chaque dossier.
- `tools/pspy` : **pas entièrement sous MIT**. Les fichiers repris d'ispy / mtest gardent les conditions de leurs auteurs (crédits conservés, sources distribuées avec toute modification) ; voir [`tools/pspy/NOTICE`](tools/pspy/NOTICE). Les fichiers ajoutés pour pspy sont sous MIT.
- `tools/tdis`, `tools/topologie`, `docs` : licence MIT, mêmes termes que [`tools/ncmcfg/LICENSE`](tools/ncmcfg/LICENSE).
- `tools/helios-rm/b008mc2.rm` : GNU GPL v3, comme Helios-NG, car il reprend `/helios/etc/B008SCSI.RM` de la distribution Helios (voir l'en-tête du fichier).

## Marques et logiciels tiers

Ce dépôt n'est affilié ni à Parsytec, ni à ISRA VISION, ni à INMOS. Leurs noms et ceux de leurs produits sont des marques de leurs propriétaires et ne servent qu'à dire pour quel matériel sont les outils. Aucun logiciel Parsytec n'est inclus (ni binaire, ni microcode du NCM, ni désassemblage) : les outils ont été écrits à partir des manuels et d'essais sur la machine. Les pilotes Helios de Parsytec cités (`pa_c.d`, `pa_ra.d`…) sont ceux de Helios-NG, sous GPL v3.
