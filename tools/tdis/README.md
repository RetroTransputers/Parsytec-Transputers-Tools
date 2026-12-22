# tdis — minimal transputer disassembler

*Version française : [LISEZMOI.md](LISEZMOI.md)*

`python3 tdis.py file [start] [end]`: disassembles T800 code (direct instructions, `pfix`/`nfix`,
indirect `opr` operations, FPU included) from byte `start` (0x74 by default) to `end`.
Used for `NCMCTRLM.CEX` (0x50-byte TDS header: `python3 tdis.py NCMCTRLM.CEX 0x50`) and the GDS-II drivers.
No flow analysis: data mixed with code is disassembled as code.
