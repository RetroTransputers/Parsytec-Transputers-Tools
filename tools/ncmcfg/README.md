# ncmcfg: configuring a MultiCluster-2 network through ConfigIn

*Version française : [LISEZMOI.md](LISEZMOI.md)*

`ncmcfg` reads a Parsytec `.dsc` file and configures the network of an MC2/32 in one go through the network configuration manager (NCM 3.0). It goes through the **Config In** link, in the NCM's "non-interactive" mode (NCM manual p. 71-73, notes §18.1). It is the equivalent of what you do by hand in MTOOL, channel by channel, but without the "ringing" of a user entry, which fails with `saconfig` / `hconfig` (notes §18.4).

Sequence sent: open (`#54494E49`, the NCM returns its version), reset of the NCUs (14, unless `-k`), connections (11), processor reservation (17), close (99). Under DOS, the tool only touches the host board's reset with `-l` (relay, see below), and never touches analyse.

The program's messages are in French; this README quotes them as printed, with a translation.

MIT licence (see `LICENSE`).

## Options

```
ncmcfg [-v] [-n] [-c] [-r out.dsc] [-u n] [-x] [-p bridges] [-k] [-q] [-t ms] [-b address] [-l link] [-j log] [-h] [file.dsc]
  (no file: interactive NCM monitor)
  -v      NCM version only (no configuration)
  -n      show the plan without sending anything (needs a .dsc file)
  -c      compare the NCM configuration with the .dsc (read only, see below)
  -r f    read back the NCM configuration and write it as a .dsc (see below)
  -u n    user 1..8 (1)
  -x      keep the file's exact links (otherwise even/odd renumbering)
  -p l    bridges cabled between the even NCU and the odd NCU, e.g. 88-95 (see below)
  -k      no reset (14)
  -q      quiet
  -t ms   timeout for a reply (5000)
  -b adr  DOS: I/O address of the B004/B008 host board (0x150)
  -j f    log of the link traffic (every mode that opens the link)
  -h, -?  this help
  -l n    link of the transputer connected to ConfigIn:
            Helios: link of the transputer running ncmcfg, 0..3 (0)
            DOS: link of the host board's transputer, 1..3; loads a relay
            (B004 wired for boot_ncm -l 3: -l 3). Without -l, the PC
            adapter must be connected directly to ConfigIn.
```

(The help printed by the program is in French.)

Exit codes: 0 success, 1 file, plan or options, 2 link or NCM (no board, no reply, refusal, invalid version), 3 differences found by `-c`.

The `.dsc` file starts with two comment lines; blank lines before them do not count (8 of Duncan's 10 files have one).

**Several user entries (an `ncmcfg` addition, not in the Parsytec tools).** Host `10000` is connected to the entry given by `-u`. Numbers `10001` to `10008` name entries 1 to 8 explicitly (NCU 0, channels 64 to 71), each with its own `PROCESSOR` line and a single link. Example, a USER1 – 0 – 1 – USER2 chain:

```
PROCESSOR 0 10000
PROCESSOR 1 10002
...
LINK 10000 0, 0 0
LINK 1 0, 10002 0
```

An entry cannot be used twice (`10000` with `-u 2` and `10002`: refused). With several entries, write links that are already compatible (even-even, odd-odd, even host links) and use `-x`: automatic renumbering can only make one host link per network even, and may fail. With a bridge (`-p`), the host link left odd goes through the bridge instead of failing. `-r` writes the lowest entry read back as `10000` and the others as `1000n`. `dsc2rm` only connects the file's first host link to the Helios root. **Not checked on the machine**: that the NCM accepts, as operator, a connection on another user's entry (deduced: it is a switch connection like any other).

Examples for DOOM in `exemples/` (notes §18.24, §18.25, §18.34, §18.35): `doom3x8.dsc` (3 blocks of 8, host on node 0) and `doom3x10.dsc` (USER1 – 1100 – 1200 – 1300 – USER2, 3 clusters of 10, nodes 30-31 as bridges, GDS-II as 1400), as well as `doom3vpu1.dsc` and `doom3vpu2.dsc` (first trial on the 3 VPUs alone from the B004: USER1 – 1100 – 1200 – 1300, without then with the GDS-II; same connections as in `doom3x10.dsc`), each produced by its `gen_*.py` script. `doom3x10b.dsc` and `doom3vpu3.dsc` are the variants without USER2: 1300 L0 goes to GDS-II link 2, which gives 1300 a 2nd link to the GDS-II and the GDS-II 4 inputs (`gen_doom3x10.py b`, `gen_doom3vpu.py 3`). `pont8.dsc` is for trying the bridges between NCUs (see below). Each example has its diagram next to it, under the same name as `.png` (see [`tools/topologie`](../topologie/README.md)).

An invalid version (`0xFF` bytes, major outside 1..9) is fatal. A plausible version other than 3 only gives a warning.

## Interactive monitor

`ncmcfg` without a `.dsc` file opens the NCM monitor (word 13, like `M` under MTOOL): the NCM screen, 80 × 25, is decoded and copied to the console, and keys are passed to the NCM. The NCM menu is displayed (`S` NCU status, `U` processors, `X` channels, `Q` quit). `Q` returns the NCM to its normal state. **`F10`** quits `ncmcfg` alone, without `Q`: the NCM then stays in interactive mode; run `ncmcfg` again and type `Q`. `Ctrl-C` does the same.

**The monitor has never been tried on a real NCM (delivery 2); for the first trials, keep checking in MTOOL (`M`, never `L`; `S`, pages, `Q`).**

Under Helios, the monitor does not exist (code 1).

With no contact after 3 s: « pas de contact avec le NCM » (no contact with the NCM), code 2. Under DOS, on a B004 wired for `boot_ncm -l 3`, the relay is needed: `ncmcfg -l 3`, or once and for all `SET NCMCFG=-l 3`.

**`NCMCFG` variable**: its words (separated by spaces or tabs, 32 at most, 255 characters at most) are placed before those of the command line, which take precedence. A file name is refused there. Empty or made of blanks, it is ignored.

**`-j file`**: log of the link traffic, one line per word sent (`ms > word`) and per group of bytes received (`ms < bytes`), complete after `Q`, `F10` or `Ctrl-C`; under DOS it is committed to disk at each key sent (DOS function 68h), elsewhere it is only flushed at each line. The log file can be neither the `.dsc` nor the `-r` output (code 1).

## Recommended trials, in order

On a B004 wired as for `boot_ncm -l 3`, under DOS, after `boot_ncm`: add `-l 3` to every command.

Monitor trial: `ncmcfg -j s.txt`, then `S`, one page, then `Q`, and send back `s.txt` (the log holds the NCM screen byte by byte).

1. `ncmcfg -v` (B004: `ncmcfg -l 3 -v`): opens non-interactive mode and prints the version. `NCM 3.0` is expected. Nothing is configured. If nothing replies, check the ConfigIn cable, that the NCM is started (`boot_ncm`), the `-b` address and the `-l` link.
   - Without `-l`, on a B004 wired for `boot_ncm -l 3`, the tool answers « ouverture : erreur d'entree-sortie sur le lien » (open: I/O error on the link) after 5 s (Duncan's first trial, 2026-12-14): the bytes go to link 0 of the board's transputer, which nobody reads. Nothing is sent to the NCM.
   - With `-l`, the tool first prints « relais charge : lien 0 <-> lien 3 du transputer de la carte » (relay loaded: link 0 <-> link 3 of the board's transputer). If the NCM then stops replying, while it replied before: the reset of the board's transputer may have reset it (see "Relay"). Run `boot_ncm` again and report it.
2. `ncmcfg -n file.dsc`: shows the link renumbering, the connections per NCU and the reserved processors, without sending anything. Read it over.
3. `ncmcfg file.dsc`: sends the configuration. Then check in the NCM monitor, under MTOOL, that the channels are those shown in step 2:
   - start MTOOL and `NCM.control` as usual, then type **`M`** (Start NCM monitor). **Never `L`**: `L` reloads the NCM and erases the configuration;
   - `S` (Show NCU status): one screen per NCU and per level (link, then reset). The `a <> b` pairs must be those of the `NCU 0 :` and `NCU 1 :` lines of step 2, in any order and either way round. A `->` or a `==` signals a problem;
   - `U` (processors): those of the `reserves :` (reserved) line as `USR 1` (or the user given by `-u`);
   - `X` (channels): the channels of the pairs marked busy;
   - `Q` to quit. Only `S`, `U`, `V`, `X` and `Q` leave the configuration unchanged.
   - Loading MTOOL resets the B004's transputer: this has no effect on the NCM (observed with `-l 3`).

## DOS version

The `ncmcfg.exe` executable (16-bit DOS, large model) is built here with OpenWatcom v2:

```
make -C tools/ncmcfg dos     # -> build/ncmcfg/ncmcfg.exe
```

`WATCOM` (default `~/opt/openwatcom`) points to the installation. The code is compiled as strict C89 (`-za`), warnings as errors.

The C012 layer (`link_c012.c`, port access through `port_*`) talks to the host board's C012 by polling (notes §18.9, IMS B008 guide table 7 p. 30): data at `base+0` / `base+1`, status at `base+2` / `base+3` (bit 0). At start-up, it writes 0 to `base+2` and `base+3` (interrupts off, like `initC012`). Delays are measured with `clock()` (55 ms steps). If both status registers read `0xFF` (bus with no board), the tool stops: « aucune carte a l'adresse 0x... » (no board at address 0x...), code 2.

### Relay (`-l`)

On the B004, the PC adapter (C002) only reaches link 0 of the board's transputer ("Link" jumper, B004 manual §1.7). When ConfigIn is on another link of that transputer, `ncmcfg -l n` does what `boot_ncm` does: it goes through that transputer.
1. It resets the board's transputer (`doReset` from the B008 guide, appendix C: analyse to 0, reset to 1 then 0; registers `base+0x11` and `base+0x10`). On the B008, the C012 is reset at the same time (`Mod0Reset` signal, schematic p. 49).
2. It sends it through link 0 a 70-byte boot packet (`relay.c`): two processes that copy, byte by byte, link 0 to link n and link n to link 0.
3. The NCM protocol then goes through this relay, with no other change.

The relay follows the transputer's boot-from-link convention (first byte = length, code loaded at MemStart, Wptr = first free word after the code, low priority; instruction set appendix and INMOS technical note 34 on transputer.net). It starts by moving its workspace (`ajw`), then initialises the process queues and the link words, like the boot program of note 34. It depends neither on MemStart (T4 or T8) nor on the word size.

**Effect of the reset on the NCM:**
- **B004: no effect, observed by Duncan on 2026-12-14** (`PIPE16.DSC`, all three trials with `-l 3`). The subsystem port is a software-controlled latch that is not connected to the board's reset (B004 manual §2.2.4). However, **Down** copies the board's reset: nothing that must survive should be connected to it.
- **B008:** a TRAM that has a subsystem port must reset this port when it is itself reset (B008 guide §2.3.1). Pin 33 of the D37 therefore follows the reset of slot 0. If ConfigIn's reset is wired to this pin, `-l` will erase the NCM. On the B008, prefer the Helios version.

**Test on a PC:** `tests/test_relay.c` holds a small transputer emulator. It boots the packet as after a reset (memory, queues and link words filled with arbitrary bytes), passes bytes both ways, and checks that no descriptor word overwrites the code. It is tried for links 1, 2, 3 and for MemStart `#80000048` (T4) and `#80000070` (T8).

### Trial in an emulator

Under DOSBox 0.74 (no board), `ncmcfg.exe -n pipe3.dsc` gives exactly the same output as the simulated version. `-v` detects there that no board is present and exits with code 2.

## Windows version

The `ncmcfgw.exe` executable (32-bit console program for Windows 98, NT and XP) shares the C012 link code with the DOS version: only port access (`port_win.c`) and the console (`con_win.c`) change. It is built with OpenWatcom v2:

```
make -C tools/ncmcfg win     # -> build/ncmcfg/ncmcfgw.exe
```

`port_win.c` and `con_win.c` include `windows.h`, which `-za` refuses: these two files are compiled separately, without `-za`. The rest is strict C89.

- **Windows NT, XP (2000: deduced)**: direct port access is forbidden. You need `inpout32.dll` (functions `Inp32` and `Out32`), placed next to `ncmcfgw.exe`, and probably administrator rights for its driver. Without it, the tool stops with « acces aux ports impossible sans inpout32.dll » (port access impossible without inpout32.dll).
- **Windows 98 (95 and Me: deduced)**: direct port access (`inp`/`outp`), no DLL; `inpout32.dll` is used if present.
- Same command line as under DOS (`-b`, `-l`, `NCMCFG`). The monitor uses the first 25 lines of the console; `F10` quits it.
- **Never tried**: this version has only been compiled (PE32 console), on the Linux development PC, with no Windows machine and no board. To be tried by Duncan.

## Checking with -c

```
ncmcfg -c [-u n] [-x] [-t ms] [-j log] file.dsc
```

Compares the NCM's switched configuration with the plan of the `.dsc` (same `-u` and `-x` as when sending), read only. The autopilot only sends the NCM 13 (open the monitor), `S` (NCU status pages) and `Q` (back to normal state): nothing changes the configuration. `Ctrl-C`: the tool tries to leave the NCM monitor (`Q`); under DOS, the exit code is not guaranteed. The read timeout is `-t` (5000 ms by default). Also under Helios, without a console. Incompatible with `-n`; without a `.dsc` file, the help is printed (code 1).

Exit codes: 0 matches the plan, 3 differences at link level (pair missing, extra, one-way or in error), 2 link error, no reply from the NCM, screen page not recognised (see the `-j` log) or interruption, 1 file, plan or options.

The « attention : ... » (warning) lines concern the reset level: what is expected there is deduced (manual p. 52, to be confirmed) and these differences do not change the exit code.

**`-c` has never been tried on a real NCM (delivery 2); for the first trials, keep checking in MTOOL (`M`, never `L`; `S`, pages, `Q`).** The manual check under MTOOL remains the reference: `M`, then `S`, go through the pages, then `Q`.

## Reading back the configuration (-r)

```
ncmcfg -r out.dsc [-t ms] [-j log]
ncmcfg -r out.dsc -c [-u n] [-x] file.dsc
```

Reads the NCM's switched configuration through the monitor's `S` screens (read only, same autopilot as `-c`: 13, `S`, `Q`) and writes it as a `.dsc` with physical processor and link numbers. This file can be replayed with `ncmcfg -x out.dsc`. The main purpose is to check a configuration: you read back what is actually switched and compare it by eye, or with `-n -x`.

- Only the `<>` pairs of the link level are written. A user entry becomes `PROCESSOR 0 10000`, link 0; for a user other than 1, a comment gives the `-u` to use when replaying.
- What cannot be translated (unknown channel, one-way pair `->`, pair in error `==`, second user) becomes a comment line `-- NCU ... non traduite` (not translated), and `ncmcfg` reports it on `stderr` with the number of pairs. `--` lines are ignored when reading (NCM manual p. 115); the first two non-blank lines of a `.dsc` remain comments whatever they contain.
- With a `.dsc` and `-c`, the file is written, then the configuration is compared with the plan (exit code of `-c`). A `.dsc` without `-c` is refused (code 1); `-r` is incompatible with `-n`.
- The output is opened before the link (failure: code 1). An existing file is only replaced after a successful read, and the `.dsc` read by `-c` cannot be the output (code 1). If reading fails, a file created by `-r` is deleted and a pre-existing file is left intact: never a truncated `.dsc`. Same exit codes 2 as `-c`. Also under Helios.

**`-r` has never been tried on a real NCM (delivery 2); for the first trials, keep checking in MTOOL (`M`, never `L`; `S`, pages, `Q`).**

## Bridges between the NCUs (-p)

```
ncmcfg -x -p 88-95 file.dsc
ncmcfg -c -x -p 88-95 file.dsc
ncmcfg -r out.dsc -p 88-95
```

On an MC2/32, links 0 and 2 of each processor arrive at the even NCU, links 1 and 3 at the odd NCU: an L0/L2 ↔ L1/L3 connection is impossible. A **bridge** is a cable between a free channel of the even NCU and a free channel of the odd NCU. Parsytec does the same between two MC2/32s to build an MC2/64 (NCM manual, fig. 1.7 p. 24; notes §18.32). A cross-parity connection takes a bridge and becomes two pairs:

- on the even NCU: channel of the even link `<>` even channel of the bridge;
- on the odd NCU: odd channel of the bridge `<>` channel of the odd link.

A host link on an odd link goes the same way (the user entry is on the even NCU). The NCM knows nothing about these cables: `ncmcfg` sends the pairs of both NCUs itself (command 11). The Helios driver `pa_c.d`, which asks the NCM for its connections, therefore cannot switch them (deduced). `dsc2rm` warns when a `.dsc` contains an even - odd connection.

**`-p` syntax.** Comma-separated items, each `e[-e2][:o[-o2]]` in decimal. `e..e2` are channels of the even NCU, `o..o2` the channels of the odd NCU facing them, in order; without `:o`, the same numbers. A range may go down. Examples:

| `-p` | bridges |
|---|---|
| `88-95` | 88↔88, 89↔89 … 95↔95 (StExE4 ↔ StExO4, straight cable) |
| `88-95:95-88` | 88↔95, 89↔94 … 95↔88 (same cable, order reversed) |
| `88:90,89:91` | two bridges, any numbers |

Refused (code 1): a channel outside 0..95; a channel of processors 0 to 31 (0 to 63, always wired); a channel used twice; more than 16 bridges; a channel used by the file (user entry in use, or one of the two channels of a special processor present, on either NCU). A bridge on channels 64 to 71 of the even NCU (user entries) gives a warning: see the risks below. `-p` can also come from the `NCMCFG` variable.

**Using the bridges.**
- With `-x`: each even - odd connection, and each odd host link, takes the next bridge, in the order of the `LINK` lines. More cross connections than bridges: refused (code 1, « plus de pont libre », no free bridge left).
- Without `-x`: a file that is already compatible is kept as is, with no bridge; otherwise the links are renumbered, with no bridge. A bridge then only serves a host link left odd (several user entries). To use the bridges, write the links you want and use `-x`.
- `-n` adds a line `ponts (2 sur 8) : 0 L2 - 1 L1 par 88:88 ; ...` (bridges, 2 of 8: ... through 88:88) to the plan (absent when no bridge is used).
- `-c`: same `-x` and `-p` as when sending. It compares the pairs of both NCUs, bridge pairs included. **It only sees the switches, not the cable**: only a trial of the chain (below) checks the cable.
- `-r` with `-p`: a pair of the even NCU touching a bridge's channel `e` and a pair of the odd NCU touching its channel `o` become a single `LINK` line again. These lines are written last, in bridge order, and the header recalls `-- ponts entre NCU : rejouer avec -p 88:95,...` (bridges between NCUs: replay with -p ..., expanded form). The file replays with `-x` and this `-p`. Half a bridge without the other half stays as a comment (`-- pont e:o : seule la moitie du NCU n`, only the half on NCU n). Without `-p`, the pairs on a bridge's channels are not translated.

**StExE4 ↔ StExO4 cabling (trial planned by Duncan, 2026-12-20).** Duncan has connectors and 64-conductor twisted-pair ribbon cable.
- StExE4 carries channels 88-95 of the even NCU, StExO4 channels 88-95 of the odd NCU (notes §17.3). Both are free on Duncan's machine: the ribbons of the MC2/64 extension are not in the chassis (Duncan, 2026-12-16, notes §18.5). That makes 8 bridges: `-p 88-95`.
- **The cable must cross**: each link (and reset) output on one side goes to the matching input on the other. A straight cable between two identical sockets would put outputs face to face: nothing would get through, and two outputs shorting each other could be damaged (deduced). Check the cable with an ohmmeter before connecting it.
- **The pinout of the StEx sockets (64 pins, 8 UniLinks) is not in our documents: to be confirmed**, for example by following with a tester the wires of an existing breakout (StEx → 8 HE10).
- The order of the channels at the far end depends on how the cable crosses. If channel 88 arrives on 88: `-p 88-95`. If the cable reverses the order: `-p 88-95:95-88`. Otherwise, a list of `e:o`. The trial below tells.
- A bridged connection goes through two C004 switches and one more cable, like the connections between the two halves of an MC2/64.

**Risks.**
- Bridge on the user entries (channels 64-71 of the even NCU, for example HE10 ribbons between StExE1 and StExO1): the NCM watches the reset of these entries (ringing, notes §18.4 and §18.11.3). A reset arriving through the bridge looks like a user request and disconnects the network. The reset wires of these ribbons must then be cut. StExE4 ↔ StExO4 does not have this problem.
- **Not checked**: that the NCM accepts, in non-interactive mode, pairs on channels 88-95 (and 64-71 of the odd NCU). If it refuses them, sending stops on a refusal of command 11 (code 2).

**Trial: `exemples/pont8.dsc`.** It is a host – 0 – 1 – … – 8 chain: link 2 of each node is connected to link 1 of the next one. Each of the 8 connections takes a bridge, in order 88 to 95.
1. `ncmcfg -n -x -p 88-95 PONT8.DSC`: the plan, 17 pairs; the line `ponts (8 sur 8)`.
2. `ncmcfg -x -p 88-95 PONT8.DSC`: sending. A refusal (code 2) means the NCM does not accept these channels.
3. `ncmcfg -c -x -p 88-95 PONT8.DSC`: « conforme au plan (17 paires sur 2 NCU) » (matches the plan, 17 pairs on 2 NCUs). In MTOOL (`M`, then `S`), you see `2 <> 88` on the even NCU and `88 <> 16` on the odd one.
4. Boot the chain, or explore it from the host. If node 0 finds node 1 on its link 2, and so on, the cable is straight. If it finds node 8, the order is reversed: start again with `-p 88-95:95-88`. If nothing replies, the cable does not cross, or the resets do not get through.

## Helios version

To be compiled on the machine, with the Helios C compiler:

```
c -o ncmcfg main.c plan.c dsc.c route.c chan.c pont.c ncm.c relay.c vscr.c tt.c journal.c intr.c verif.c path.c link_hel.c
```

The Helios layer (`link_hel.c`) follows listing 13 of the *Helios Application Guide* (p. 70-72, notes §18.7): `LinkData`, then `Configure` in `Link_Mode_Dumb` if needed, then `LinkIn` / `LinkOut` with a timeout (in microseconds). It refuses a link that carries the Helios network. At the end, the link stays in dumb mode (it is connected to ConfigIn).

The `fake_helios/` folder holds minimal headers written here, used only to check the syntax on a PC (`make check`).

## dsc2rm: from .dsc to Helios resource map

`dsc2rm` is a separate program that converts a `.dsc` into a Helios resource map (`.rm`) whose inner block carries the line `Configure { driver; ...; pa_c.d }`. The MC2 described by the `.dsc` can then be booted from Helios.

```
dsc2rm [-h name:link] [-o options] [-t template.rm] file.dsc out.rm
```

- `-h name:link`: name of the root processor (1 to 8 alphanumeric characters) and its link to the MC2 (1 to 3). Default `00:3`. Link 0 is refused: it goes to the I/O server.
- `-o options`: options for `pa_c.d`. Default `inmos MC2/32-2`.
- `-t template.rm`: existing map, copied as is (byte for byte) except the line that, without blanks, reads `#NCMCFG`: it is replaced by the block, from `\t{` to `\t}`. There must be exactly one such line (otherwise an error). Without a template, a minimal map is written.
- The MC2 processors are named `01`, `02`... in the order of the `PROCESSOR` lines; a special processor (1100 to 1800) keeps its logical number. The first processor connected to host 10000 is the one the root must declare (`~01` by default): the root gets `~01` on its link, and this processor gets `~<root>` on its link to the host. With a template, `dsc2rm` reminds on `stderr` what the root must declare, and warns if `~01` appears nowhere in the template.
- An even - odd connection (or an odd host link) in the `.dsc` gives a warning: `pa_c.d` cannot switch it, only `ncmcfg -x -p` can (see the bridges). The map is written anyway.
- The file is written with CRLF, on every platform. A `.dsc` written by `ncmcfg -r` is accepted. Exit codes: 0 or 1.

Relation with `tools/helios-rm/b008mc2.rm`: this map is that of a `pa_c.d` trial from a B008. To generate it, replace in `b008mc2.rm` the inner lines `Reset`, `Configure` and `processor 01` to `04` (the `\t{` ... `\t}` block after `processor IO`) with a single `#NCMCFG` line, and pass this file with `-t`. The block produced for the 4-node `.dsc` is that of `b008mc2.rm`, apart from the comment lines (with `-o "debug inmos MC2/32-2"` for the `Configure` line of that map).

Executables: `dsc2rm.exe` (DOS) and `dsc2rmw.exe` (Windows), in `build/ncmcfg/` (`make dos`, `make win`). They have been built but never run, neither under DOS nor under Windows. The template is read in two passes, with no buffer and no size limit; everything is checked before opening the output, so a validation failure does not touch an existing map. The output can be neither the template nor the `.dsc` (code 1); a pre-existing output file is never deleted by `dsc2rm` (only a file it created is, after a write failure).

Under Helios: `c -o dsc2rm dsc2rm.c rm.c dsc.c path.c`.

## Tests on a PC

```
make -C tools/ncmcfg check   # core tests, fake NCM, Helios syntax, DOS and Windows exes if OpenWatcom is present
```

## Points not checked

- **Channel table** (`chan.c`): deduced from the NCM manual (p. 128, 133), never compared with a real configuration. Trial 3 (`S` / `X`) settles it.
- **GDS-II and special processors** (1100-1800): the table on p. 128 disagrees with notes §17.3. We follow §18.5.
- **Code 22** of the protocol: not used; only code 17 reserves the processors.
- Return value of `LinkIn` / `LinkOut` (0 = success): deduced from listing 13, to be confirmed under Helios.
- Relay (`-l 3`): confirmed by Duncan on 2026-12-14 on his B004 (notes §18.16). Links 1 and 2 have not been tried; the emulator in `tests/test_relay.c` follows the boot convention published by INMOS, but not the detail of the link hardware.
- Monitor, `-c` and `-r` (delivery 2): Duncan's first real log on 2026-12-16 (notes §18.23; real logs stay out of the repository, and `tests/test_main.sh` replays them if they are in `NCMCFG_JOURNAUX`). It showed two differences, fixed since:
  - the page header reads `N C U  0   link board.` (spaced letters; `reset board.` for the reset level): delivery 2 did not recognise it (« page d'ecran non reconnue », screen page not recognised);
  - any key moves to the next page, and the key on the last page is taken as a menu command: `-c` and `-r` therefore send `Q` on each page, and the `Q` of the last one (page 4) leaves the monitor.
  - A page with no connection shows `No connections.`.
  - Second trial the same day (delivery 2.1): sending accepted, then `-c` « conforme au plan (5 paires sur 2 NCU) »; link and reset pages identical.
  - Still to see: whether the NCM menu answers 13 after leaving with `F10`.
- Bridges (`-p`, 2026-12-20): checked in simulation only (fake NCM). Neither the StExE4 ↔ StExO4 cable, nor the NCM accepting pairs on channels 88-95, nor the resets getting through have been tried.
- Bits 1-7 of the C012 status registers: undocumented; the "no board" detection assumes they read 0 on a real board.
- Under Helios, a `LinkIn` timeout and a `LinkIn` error cannot be told apart: on a doubtful « pas de reponse » (no reply), try again with a larger `-t`.

## Sources

- *MultiCluster-2 Network Configuration Manager* (Parsytec), p. 16-23, 69-73, 128-141: notes §18.1-18.6.
- *Helios Application Guide* (Helios 1.15), p. 70-72: notes §18.7; Helios headers `link.h`, `config.h`, `helios.h`.
- *IMS B008 User Guide and Reference Manual*, table 7 p. 30, appendix C p. 32-33: notes §18.9; schematic p. 49 (C012 reset).
- *IMS B004 user manual*, §1.7 (Link jumper) and §2.2.4 (subsystem latch).
- INMOS, technical note 34 and instruction set appendix (transputer.net): boot from link.

The "notes §…" references point to the DOOM porting notes (see the [top-level README](../../README.md)).
