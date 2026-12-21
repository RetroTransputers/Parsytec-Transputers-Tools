# Outils pour Parsytec MultiCluster-2 : tests sous Linux et executables DOS.
# Les executables DOS / Windows sont ranges dans build/<outil>/.

check: check-ncmcfg check-pspy check-mire

# ncmcfg (et dsc2rm) : tests du coeur, faux NCM, syntaxe Helios, exe OpenWatcom
check-ncmcfg:
	$(MAKE) -C tools/ncmcfg check

# pspy : ispy/mtest de philpem + mode Parsytec
check-pspy:
	$(MAKE) -C tools/pspy check

# Mire G300 de la GDS-II : version simulee et verifications
check-mire:
	$(MAKE) -C tools/g300mire check

clean:
	rm -rf build
	$(MAKE) -C tools/g300mire clean
	$(MAKE) -C tools/ncmcfg clean
	$(MAKE) -C tools/pspy clean

.PHONY: check check-ncmcfg check-pspy check-mire clean
