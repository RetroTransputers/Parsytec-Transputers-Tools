# Parsytec-Transputers-Tools
Tools Parsytec Transputer Hardware (Multicluster 2...)

*Version française : [LISEZMOI.md](LISEZMOI.md)*

Tools for Parsytec transputer machines (MultiCluster-2, NCM network configuration manager, GDS-II board), written for a MultiCluster-2/32 under Helios 1.31 with a B004 or B008 host board in a PC running DOS. They were born from the DOOM port to this MC2 ([doom-transputer](https://github.com/cdeletre/doom-transputer)) and now live here.

## Contents

| Folder | Tool |
|---|---|
| [`tools/ncmcfg`](tools/ncmcfg) | `ncmcfg`: configures the MC2/32 network through the NCM's Config In link, from a `.dsc` file (DOS, Windows, Helios). Checks (`-c`) and reads back (`-r`) the configuration, handles bridges between NCUs (`-p`). `dsc2rm`: from `.dsc` to Helios resource map (`.rm`). |
| [`tools/pspy`](tools/pspy) | `pspy`: INMOS `ispy` / `mtest` (philpem's version) for DOS, with a Parsytec mode (`/pa`) that resets the MC2 nodes. Compares the network found with a `.dsc` (`/d`) and tests an address range (`/t`). |
| [`tools/g300mire`](tools/g300mire) | Test pattern for the GDS-II's G300 (640×480, 8 bits) and VSYNC frequency measurement. |
| [`tools/topologie`](tools/topologie) | Diagrams of the `ncmcfg` `.dsc` examples, as PNG next to each file; each diagram is checked against its file's `LINK` lines. |
| [`tools/helios-rm`](tools/helios-rm) | Test Helios resource map for the MC2 from a B008. |
| [`tools/tdis`](tools/tdis) | Minimal transputer disassembler (`tdis.py`) and annotation of Helios library calls (`hannot.py`). |
| [`docs`](docs) | Correspondence between transputers, nodes, NCU channels and StEx / HE10 plugs (`correspondances-MC2.md`, also as PDF, in French); NCM boot and network configuration (`MC2-boot-config.md`), manual of the Parsytec tools under Helios 1.31, INMOS ↔ UniLink converter (in French). |

Each tool has its README (in English) and its LISEZMOI (in French): options, recommended trials, points not checked on the real hardware. The programs' messages are in French.

## Building and testing

Under Linux, with `gcc`. The DOS and Windows executables need OpenWatcom (`wcl`, `wcl386`).

```bash
make check          # everything
make check-ncmcfg   # ncmcfg and dsc2rm: tests, fake NCM, Helios syntax, DOS / Windows exes
make check-pspy     # pspy: tests on a fake MC2, DOS exe
make check-mire     # G300 pattern on a simulated G300
make check-topo     # diagrams of the .dsc examples, checked against their files
```

The executables are placed in `build/ncmcfg/` and `build/pspy/`. The Helios version of `ncmcfg` and the pattern are compiled under Helios (see their README).

## Reference notes

Sources and comments often refer to "notes §17…" or "notes §18…". These are the DOOM porting notes (`docs/DOOM-transputer-port-notes.md` in the doom-transputer repository, in French): hardware facts, pages of the Parsytec and INMOS manuals, trials on the machine. They stay in that repository (`main` branch). Each README also gives its direct sources (manual pages).

## Licences

- `tools/ncmcfg`, `tools/g300mire`: MIT licence, `LICENSE` file in each folder.
- `tools/pspy`: **not entirely MIT**. The files taken from ispy / mtest keep their authors' terms (credits kept, sources distributed with any modification); see [`tools/pspy/NOTICE`](tools/pspy/NOTICE). The files added for pspy are MIT.
- `tools/tdis`, `tools/topologie`, `docs`: MIT licence, same terms as [`tools/ncmcfg/LICENSE`](tools/ncmcfg/LICENSE).
- `tools/helios-rm/b008mc2.rm`: GNU GPL v3, like Helios-NG, because it reuses `/helios/etc/B008SCSI.RM` from the Helios distribution (see the file header).

## Trademarks and third-party software

This repository is not affiliated with Parsytec, ISRA VISION or INMOS. Their names and those of their products are trademarks of their owners and are only used to say which hardware the tools are for. No Parsytec software is included (no binary, no NCM microcode, no disassembly): the tools were written from the manuals and from tests on the machine. The Parsytec Helios drivers mentioned (`pa_c.d`, `pa_ra.d`…) are those of Helios-NG, under GPL v3.
