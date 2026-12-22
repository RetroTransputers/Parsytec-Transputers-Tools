# topologie: diagrams of the `.dsc` files

*Version française : [LISEZMOI.md](LISEZMOI.md)*

Draws the topology of an `ncmcfg` `.dsc` file in the style of the INMOS diagrams: one box per processor, one wire per connection, and the physical link number at each end of the wire. Each example in [`tools/ncmcfg/exemples`](../ncmcfg/exemples) has its PNG diagram next to it, under the same name (`doom3x10.dsc` → `doom3x10.png`).

| Example | Diagram |
|---|---|
| `doom3x8.dsc`: 3 blocks of 8, 3 T805 masters, GDS-II | [`doom3x8.png`](../ncmcfg/exemples/doom3x8.png) |
| `doom3x10.dsc`: 3 clusters of 10, 3 T805 masters between USER1 and USER2, GDS-II, nodes 30-31 as bridges | [`doom3x10.png`](../ncmcfg/exemples/doom3x10.png) |
| `doom3x10b.dsc`: the same without USER2; 1300 L0 goes to GDS-II link 2, so the GDS-II has 4 inputs | [`doom3x10b.png`](../ncmcfg/exemples/doom3x10b.png) |
| `doom3vpu1.dsc`: the 3 VPUs alone from the B004, without GDS-II | [`doom3vpu1.png`](../ncmcfg/exemples/doom3vpu1.png) |
| `doom3vpu2.dsc`: the same, with the GDS-II | [`doom3vpu2.png`](../ncmcfg/exemples/doom3vpu2.png) |
| `doom3vpu3.dsc`: trial 2, plus 1300 L0 to GDS-II link 2 (the connections of `doom3x10b.dsc`) | [`doom3vpu3.png`](../ncmcfg/exemples/doom3vpu3.png) |
| `pont8.dsc`: chain of 9 nodes through the 8 bridges between NCUs | [`pont8.png`](../ncmcfg/exemples/pont8.png) |

The diagrams themselves are in French.

## Colours

- **blue** (« bleu »): links 0 and 2, switched by the even NCU;
- **red** (« rouge »): links 1 and 3, switched by the odd NCU;
- **purple** (« violet »): even - odd connection, which can only go through a bridge between NCUs (`ncmcfg -p`);
- **grey dotted**: free link.

## Usage

```bash
make -C tools/topologie check     # draws each diagram as PDF (build/topologie/) and checks it
make -C tools/topologie schemas   # regenerates the PNGs next to the .dsc files (pdftoppm, poppler-utils package)
```

Each script takes the `.dsc` and the PDF to write, for example `python3 -I -B doom3x10.py doom3x10.dsc doom3x10.pdf` (`doom3vpu.py` first takes the trial number, 1, 2 or 3; `doom3x10.py` takes `b` first for the variant `doom3x10b.dsc`). **The script checks that the wires drawn are exactly the file's `LINK` lines** and stops on a difference (« ecart avec le .dsc », difference with the .dsc). A diagram therefore cannot drift from its file without `make check` failing. `make check` also checks that each `.dsc` in `exemples/` has its PNG.

The layout is done by hand, one script per diagram; `topopdf.py` provides the rest (boxes, wires, legend, PDF). For a new example: start from the closest script, add it to the `Makefile`, then `make schemas`.

Python standard library only, DejaVu Sans fonts (`fonts-dejavu-core` package), embedded in the PDF.

## Licence

MIT, same terms as [`tools/ncmcfg/LICENSE`](../ncmcfg/LICENSE). The font code in `topopdf.py` comes from `mdpdf.py` (doom-transputer repository, MIT licence).
