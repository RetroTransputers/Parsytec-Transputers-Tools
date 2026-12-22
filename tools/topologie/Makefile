# Schemas de topologie des exemples .dsc de ncmcfg (PNG a cote de chaque .dsc).
#   make check    : dessine chaque schema en PDF dans build/topologie et
#                   verifie que ses fils sont exactement les LINK du .dsc ;
#                   verifie aussi que chaque exemple .dsc a son PNG
#   make schemas  : regenere les PNG de ../ncmcfg/exemples (pdftoppm, paquet
#                   poppler-utils)
PY  := python3 -I -B
EX  := ../ncmcfg/exemples
OUT := ../../build/topologie
DPI := 150

SCHEMAS := doom3x8 doom3x10 doom3x10b doom3vpu1 doom3vpu2 doom3vpu3 pont8

check: pdf
	@for d in $(EX)/*.dsc; do n=$$(basename $$d .dsc); \
	  test -f $(EX)/$$n.png || { echo "pas de schema pour $$d"; exit 1; }; done
	@echo "schemas : tous conformes a leur .dsc"

pdf:
	@mkdir -p $(OUT)
	$(PY) doom3x8.py  $(EX)/doom3x8.dsc   $(OUT)/doom3x8.pdf
	$(PY) doom3x10.py $(EX)/doom3x10.dsc  $(OUT)/doom3x10.pdf
	$(PY) doom3x10.py b $(EX)/doom3x10b.dsc $(OUT)/doom3x10b.pdf
	$(PY) doom3vpu.py 1 $(EX)/doom3vpu1.dsc $(OUT)/doom3vpu1.pdf
	$(PY) doom3vpu.py 2 $(EX)/doom3vpu2.dsc $(OUT)/doom3vpu2.pdf
	$(PY) doom3vpu.py 3 $(EX)/doom3vpu3.dsc $(OUT)/doom3vpu3.pdf
	$(PY) pont8.py    $(EX)/pont8.dsc     $(OUT)/pont8.pdf

schemas: pdf
	for n in $(SCHEMAS); do \
	  pdftoppm -png -r $(DPI) -singlefile $(OUT)/$$n.pdf $(EX)/$$n || exit 1; done

.PHONY: check pdf schemas
