# pspy: ispy and mtest for DOS, with a Parsytec mode

*Version française : [LISEZMOI.md](LISEZMOI.md)*

For Duncan. Last update: 2026-12-19 (`/t` option). The program is written and passes its tests on a fake MC2 under Linux. **It has never run on the real hardware.** This file says what to try and what to send back.

The `# ...` lines and messages printed by `pspy` are in French; this README quotes them as printed, with a translation.

## What it is for

`pspy.exe` is philpem's `ispy` (version 3.25, `VERSION_NUMBER` of his `check.c` at commit `1775a3c`), compiled for DOS, with three additions. It announces itself as `pspy 1.0 (December 2026)`; the upstream date of 3.25 is "January 2016".

- **The `/pa` mode.** On the MultiCluster-2, `ispy` only works on the first call after an NCM configuration. After that, only the first node replies. Our explanation (deduced, notes §18.23): the following nodes are still running the router of the previous call. With `/pa`, `pspy` resets these nodes through their Parsytec register `0xC0` and finds the network on every call, without going through the NCM again.
- **A letter at the end of the line** (`p`, `i` or `-`) that tells whether this reset worked.
- **`/d`**, which compares the network found with a `.dsc` file.
- **`/t`**, which tests an address range of a node, for example the 2 MB of VRAM of a TIP-VPU, which `ispy` and `mtest` do not see.

`mtest.exe` is the `mtest` from the same repository (version 3.22), recompiled. It reads `pspy`'s output like `ispy`'s. The `MTEST.EXE` from geekdot's kit should read it too: this is **deduced** from wotug's 3.23 sources (same `lex()`); the exact version of the kit's `MTEST.EXE` is not known.

The link to the network is `ispy`'s under DOS: the B004's C012 through I/O ports, at address `#150` by default. The `TRANSPUTER` variable (`#hex` or `hex`) or the `/l` option change it, as before.

## Options

Under DOS, `pspy` accepts `-` and `/` as option prefix. The help prints `-`. The examples below use `/`. **`mtest` only accepts `-`**, even under DOS (`SWITCHAR` in `mtest.c`): `mtest -q`, not `mtest /q`.

ispy options, unchanged (none changes meaning):

| Option | Effect |
|---|---|
| `/n` | does not reset the root (by default, the root, the B004's T800, is reset by the C012 on each call) |
| `/r` | resets the root's subsystem (the B004's subsystem port). On Duncan's setup, this wire goes to the reset of USER 1 (Duncan's answer, notes §18.23); it therefore resets the first node of the MC2, through the NCM reset-level pair that connects USER 1 to this node (**deduced**, notes §18.23) |
| `/c4`, `/cl`, `/cr`, `/cs` | read, long read, reset, set the C004s |
| `/l <name>` | link to use |
| `/f <file>` | network template read from this file |
| `/p` | network template read from standard input |
| `/x` | ignore any template |
| `/m <file>` | accepted, no effect: the name is read and never used (already so in ispy 3.23 and in philpem's version) |
| `/i` | information: the details of the exploration |
| `/h`, `/?` | help |

Added options:

| Option | Effect |
|---|---|
| `/pa` | Parsytec mode. Recognised as a whole word, upper or lower case (`/PA`). `/p` alone keeps its meaning; `/p` followed by anything other than `a` prints the help. |
| `/d <file.dsc>` | compares the network found with this plan, after the exploration |
| `/u <n>` | user entry of the plan, 1 to 8 (1 by default). Only used with `/d`. |
| `/e` | keeps the `.dsc` links as they are, like `ncmcfg -x`. Only used with `/d`. |
| `/t <n> <address> <size>` | tests the address range of node `n` (number in `pspy`'s map), address and size in hexadecimal (`90000000`, `#90000000` or `0x90000000`). See "Testing an address range". **The node stays stopped**: run `pspy /r /pa` again afterwards. |
| `/j <file>` | log: `pspy`'s trace lines (`# session Parsytec`, `# reset Parsytec`, `# lien`, `# temoin`, `# lettre`, and the « chargement rate » message) go to this file, with or without `/i`. With `/i`, they also stay on standard error. Standard output does not change. If the file cannot be opened: `pspy : journal FICHIER impossible a ouvrir` (log FILE cannot be opened), exit code 1, nothing is explored. |

**Warning: with the original `ispy`, `/pa` is read as `/p`.** It then waits for a network template from the keyboard and seems to hang. Ctrl-C to get out. That is why you must run `pspy.exe`, not `ispy.exe`.

In `/pa` mode, there are at most **254 transputers**. Number 255 is reserved for the witness program (below). Beyond that, `pspy` stops with `pspy : plus de 254 transputers, /pa impossible` (more than 254 transputers, /pa impossible).

## Examples

```
pspy /r /pa | mtest
pspy /r /pa /d doom3x10.dsc > b.txt
pspy /r /pa /i /j j.txt > b.txt
```

The first gives the RAM and its speed for each node. The second writes the network found, then the `.dsc` report, to `b.txt`. The third writes the network to `b.txt` and the trace of the `/pa` mode to `j.txt`.

**Duration (estimate, deduced from the fake MC2):** without `/i`, `pspy` writes nothing before the end. On DOOM3X10, a `/pa` call should take in the order of half a minute to a minute or two, i.e. 2 to 4 times an ordinary `ispy`: the fake MC2 counts about 10 s of waits for a call without `/pa` and 25 s with `/pa` (about 90 link resets), and under DOS each 10 ms wait actually lasts 55 to 110 ms (55 ms clock steps). The `/j` log fills as it goes: if it stops growing for several minutes, `pspy` is stuck (Ctrl-C, and keep the log).

## Testing an address range (`/t`)

`pspy /r /pa /t 4 90000000 200000 /j t.txt > t4.txt`

Tests the 2 MB from `$90000000` on node 4 of the map. This is the address of the TIP-VPU's VRAM, according to Parsytec's notice for the board, p. 6 (notes §18.28). The exploration is done first, as usual: the whole map is printed, then come the `# memoire` lines. The node number is the one in `pspy`'s map. With `/d`, the line `# dsc : noeud pspy N = processeur 1100` gives it for a master.

**How it works.** No program is loaded on the node.
- `pspy` stops the node, which goes back to waiting for a boot (as for the `/pa` reset).
- Its parent passes the bytes on as they are. `pspy` then writes and reads the node's memory with the boot protocol commands (poke and peek).
- A node waiting for a boot answers a peek with the word read, with no length in front. The parent's router takes the first 2 bytes received as the length of a packet. So `pspy` first writes, at `$80000070`, a header word holding this length, then reads this header followed by the wanted words. The parent sends the whole lot back to the PC in a single packet.

All of this is **deduced** from `ispy`'s sources (`check32.occ`) and checked on the fake MC2 only. The first trial will tell whether it works on the real machine.

**The test.** First a read of the first word. Then two passes: write the whole range, then read it back. The 2nd pass writes the complement of the 1st, so that every bit goes through 0 and 1. The pattern depends on the address and is scrambled: wrap-around can be recognised (the range is larger than the real memory, the end of the range falls back on the start), and a stuck bit is not mistaken for wrap-around. The range is erased.

**Duration (estimate):** 2 MB means about 20 MB of exchanges on the B004 link, i.e. one to a few minutes under DOS. A dot is printed on screen every 64 KB.

**The `# memoire` lines** (standard output, and the `/j` log if given):

```
# memoire : noeud 4, 90000000 a 901FFFFC (2048 Ko), 2 passes
# memoire : bon (524288 mots, 2 passes)
# memoire : noeud 4 arrete ; relancer pspy /r /pa avant tout autre essai
```

(memory: node 4, ... 2 passes; good, 524288 words; node 4 stopped, run pspy /r /pa again before any other trial.)

If there is a problem, instead of the `bon` (good) line:
- `# memoire faux : ADR lu X attendu Y (passe P) : bits faux B`: wrong word, read X expected Y, wrong bits B (16 lines at most);
- `... : valeur ecrite en ADR2, repliement ?`: ADR reads back what was written at ADR2 (wrap-around?). The real memory is probably smaller than the range;
- `# memoire : N lectures fausses sur M (...), bits faux B` (N wrong reads out of M), then `dont K repliements` (of which K wrap-arounds) if any;
- `# memoire : pas de reponse a la lecture de ADR (bus bloque ? carte absente ?)`: no reply when reading ADR (bus stuck? board missing?), the node no longer replies. On a VPU **without a VRAM daughter board**, this may be what happens (deduced);
- `# memoire : ecriture bloquee vers le noeud N, paquet de ADR a ADR2`: the same, while writing (write stuck towards node N).

After a missing reply, the node and the path to it are stuck. Everything must be reset (`pspy /r /pa`, or the NCM).

**Refused up front:**
- an address below `$80000074`. Addresses `$00000000` to `$7FFFFFFF` are registers (the `0xC0` reset is one of them), and the bottom of the internal RAM holds the link words and `pspy`'s header;
- the root (the B004's T800), a C004, a 16-bit transputer.

Exit code 1 if the test is not good, impossible, or stopped for lack of a reply.

**One node per call.** The node tested stays stopped, and the nodes behind it can no longer be reached. To test the 3 masters, make 3 calls, each preceded by a `pspy /r /pa` if needed. Do not use `/t` with `| mtest`.

## The output

One line per transputer, like `ispy`. In `/pa` mode, it ends with a letter, just before the mtest result:

```
... ] p 2044K,4
```

The `RAM,cycle` format reads "size of the range, cycles per access". `4K,1 2044K,4` means 4 KB at 1 cycle, then 2044 KB at 4 cycles.

Lines starting with `#` on standard output are messages from `pspy`. `mtest` does not take them for transputers, but copies them to its own output with one more `#` in front (`## dsc : ...`): this is what the `lex()` of wotug's 3.23 sources and of philpem's does.

The boot link speed is written with 2 decimals: `1.80M`, or `850k` below 1 MB/s. `mtest` reads it back without problems. **We do not know yet whether `ispy` 2.33 really measures more finely** or only prints more decimals (see "Questions for Duncan").

### The letters

They are **measured**: a transputer does not say who made its board, and the `0xC0` register cannot be read. So `pspy` tries the reset and looks whether the neighbour was reset.

- `p`: the reset through this node's register reset a neighbour during this call. This proves the `0xC0` register works (Parsytec board).
- `i`: a reset was tried and the neighbour is still running (a stale node still replies with a number, or the witness program still replies). INMOS board, or a Parsytec reset that does not work as expected.
- `-`: not tested. This is always the case for the root (the B004). It is also the case for a node that had, at the time of its probes, neither a stale neighbour nor a neighbour waiting for a boot.

C004 lines have no letter. Without `/pa`, there is no letter either.

**If nearly all the MC2 nodes show `i`**, the `0xC0` reset does not work as assumed. One of the three hypotheses is wrong:

- H1: a stopped node accepts a poke from its parent at address `0xC0`, and this poke reaches the hardware register;
- H2: the reset of link `l` reaches the neighbour connected through link `l`;
- H3: the sequence 0, 1, 2, 3, `1 << l` does not reset the neighbours on the other links along the way.

Everything is deduced from the Helios sources and the NCM manual, nothing is confirmed. That is exactly what the trial must show.

**On H3, a difference with Helios (deduced, to be confirmed).** Helios writes the five values back to back, in a few tenths of a µs. `pspy` sends them through the link, from the node's parent, in a single packet: a few µs pass between two values (9 bytes at link speed). The parent's router passes this packet in two pieces of 32 bytes at most; `pspy` arranges for the pause between the two pieces (a few tens of µs) to fall while the register is 0. If the register resets as soon as a bit is 1, even for a few µs, values 1, 2 and 3 could reset the neighbours on links 0 and 1 of the node, sometimes including its parent. **Symptom to watch for:** `pspy : chargement rate du noeud N, relancer pspy` (load failed for node N, run pspy again) right after `# reset Parsytec : noeud N ...` lines in the `/j` log, and a map that stops at N's parent. In that case, H3 is wrong for `pspy`: report it, do not insist.

### The witness program

To know whether a reset worked, you need a neighbour that is running before the reset. When a node has none, `pspy` creates one: a small 32-byte program, written for `pspy` and started on a neighbour waiting for a boot. It answers a router's probe with a reserved number (255), then goes back to waiting for a boot. The start of the code reuses `ispy`'s probe program; that the `rev` instruction there really gives the boot link channel is **deduced** from this program, **to be confirmed by the trial**.

## Comparing with a `.dsc` (`/d`)

`pspy /r /pa /d doom3x10.dsc [/u n] [/e]` compares the network found with the file's plan. The plan is read and routed as `ncmcfg` does. Host `10000` in the file is entry `n` (`/u`, 1 by default). The neighbour of the B004 root must be the processor connected to this entry, through the planned physical link. The other entries are not seen by `pspy`.

The report is made of `# dsc` lines at the end of standard output. Numbers are those of the `.dsc`; a node found that matches no processor of the plan is named `pspy N` (its number in `pspy`'s map). Example (numbers made up for the example):

```
# dsc : noeud pspy 1 = processeur 17
# dsc manque : 17 L3 - 18 L1
# dsc autre lien : 4 L2 - 5 L0 (prevu L1)
# dsc en trop : 6 L3 - 9 L2
# dsc en trop : 9 L1 - pspy 33 L0
# dsc absent : processeur 22
# dsc non verifie : entree utilisateur 2 (processeur 3 L0)
# dsc : 32/33 processeurs, 68/71 liaisons conformes
```

- `# dsc : noeud pspy N = processeur M`: match found (pspy node N = processor M).
- `# dsc manque` (missing): a planned connection is not there (the line `hote - 17 L0` concerns the root's link).
- `# dsc autre lien` (other link): the connection exists, but on another link than planned (`prevu`, planned).
- `# dsc en trop` (extra): a connection found is not in the plan (`pspy N`: node found outside the plan).
- `# dsc absent`: a processor of the plan was not reached.
- `# dsc non verifie` (not checked): another user entry of the plan, which `pspy` cannot see.
- The last line is the summary (processors, connections matching).

The exit code is **1** if there is a difference, or if the `.dsc` cannot be read or does not have the requested `/u` entry (message `# dsc : ...`). Otherwise 0. The exploration is printed in every case.

## Messages and exit code 1

- `pspy : chargement rate du noeud N, relancer pspy` (load failed for node N, run pspy again; on standard error), exit code **1**. A load failed during `/pa` mode. The nodes found so far are written. Just run `pspy /r /pa` again.
- `pspy : plus de 254 transputers, /pa impossible`: see above.
- The session mark comes from the clock. Two calls exactly a multiple of 255 seconds apart have the same mark and can be confused. This is rare; running again fixes it.

### Known risks (deduced, to watch)

- Before being reset, a stale node probed on its boot link **relays** the probe bytes along its old path. If they reach a node waiting for a boot, that node may end up in the middle of a boot command. Rarely, this leaves a half-booted node. The « chargement rate » message then appears, and running `pspy` again fixes it. This risk already exists with `ispy`.
- Mixed network: a node without the `0xC0` register (INMOS board) next to stale nodes. The links `pspy` cannot check stay unconnected (`...` in the map). It never resets them, out of caution. The map may then be incomplete without this being a fault.

### What `pspy` never does

- It never sends the `0xC0` reset to the root (the B004's T800).
- It never resets a link leading to one of our checked nodes, nor a C004 link or a half-connected one. A loop in the network (DOOM3X10's torus) is therefore not cut.
- Nuance: a "myself" link (the node sees itself on another of its links) **is** reset, because it may be a relay (a stale node sending the probe back). If it really is a cable connecting two links of the same node, this node may reset itself; it is then stopped and will be reloaded, so no harm done (deduced).
- It never sets bit 4 of the register (G300 reset).

## The trial to run

Each call writes to **its own file** (`>` overwrites the previous file).

0. **Configure the NCM first**, as usual: `ncmcfg doom3x10.dsc` (with `-l 3` or `SET NCMCFG=-l 3` on the B004, and the ConfigIn cable put back if needed). The first call after that is then really a first call, on a fresh network.
1. Without `/pa`, twice in a row: `pspy /r /i > a1.txt`, then `pspy /r /i > a2.txt`. You should see the symptom: `a1.txt` complete, and in `a2.txt` only the first node replies.
2. With `/pa`, twice in a row: `pspy /r /pa /i /j j1.txt > b1.txt`, then `pspy /r /pa /i /j j2.txt > b2.txt`. The letters in `b1.txt` and `b2.txt` tell whether the reset works; `j1.txt` and `j2.txt` keep the trace.
3. `pspy /r /pa | mtest > m.txt`
4. `pspy /r /pa /d doom3x10.dsc /j j3.txt > d.txt` (the NCM is already configured by step 0: no need to run `ncmcfg` again).
5. VRAM of the masters, one call per master. Number N comes from `d.txt` (`# dsc : noeud pspy N = processeur 1100`, then 1200, 1300):
   - `pspy /r /pa /t N 90000000 200000 /j t1.txt > v1.txt` for 1100, then the same with `t2.txt`/`v2.txt` and `t3.txt`/`v3.txt` for 1200 and 1300;
   - start with a VPU **that has its VRAM board**, and do the one without a board last, since it may hang everything;
   - if a `pas de reponse` (no reply) line comes out, note which VPU it was.

**Under DOS, `>` does not redirect standard error.** With `/i`, the trace (`# reset Parsytec : noeud 5 lien 2`, `# lien ...`, `# temoin ...`, `# lettre noeud ...`) also scrolls on screen; `/j` is what keeps it in a file. No more need for photos, except for a message that would not be in the files.

### What to send back

- `a1.txt`, `a2.txt`, `b1.txt`, `b2.txt`, `m.txt` and `d.txt`;
- the logs `j1.txt`, `j2.txt` and `j3.txt`;
- `v1.txt` to `v3.txt` and `t1.txt` to `t3.txt` (step 5), with, for each master, whether it has its VRAM board;
- the exact error message, if any, at which step, and whether the program returned or not (a photo is enough for whatever is not in the files).

### Questions for Duncan

- One output line from `ispy233` and one from `ispy323` **on the same network**. They will tell whether 2.33 measures link speed more finely, or only prints it with more decimals. 3.23 computes `256e6 / N`, with N a 16-bit counter; if 2.33 measures differently, `pspy`'s decimals are not more accurate. Meanwhile, only the format has changed.
- The result of the trial: do H1, H2 and H3 hold? In particular, is there a « chargement rate » right after « reset Parsytec » lines (H3, above)?

## Building

`make check-pspy` at the root of the repository runs the tests under Linux (fake MC2). The DOS executables are built with OpenWatcom and placed in `build/pspy/` (`pspy.exe`, `mtest.exe`).

## Licence

This folder is **not** under the repository's MIT licence. The imported files keep their original terms: free use as long as the credits stay intact, and any modification of `mtest` must be distributed with its sources. See `NOTICE`.

Credits: Andy Rabagliati (INMOS), author of ispy and mtest; Jeremy Thorp; Christoph Niemann; INMOS Limited; John Snowdon, Linux 3.x port; Philip Pemberton (philpem), repository https://github.com/philpem/INMOS-ispy at commit `1775a3c`. Only the added files carrying the line "Licence MIT (voir ../ncmcfg/LICENSE)" are under the MIT licence.

The "notes §…" references point to the DOOM porting notes (see the [top-level README](../../README.md)).
