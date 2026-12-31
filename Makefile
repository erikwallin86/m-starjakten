# Bygg allt som ska visas och skrivas ut: make
# Dokumenten (info, uppgifter, topplista, knasregler, start, oversikt-a3) hamnar som pdf i projektmappen.
# Övrig utdata hamnar i build/:
#   finalkort/  <papper>[_poker]/  finalkort + facit per lag (6x5); andra rutnät i <k>x<r>/
#   testsida/   testsidor för dubbelsidig utskrift
#   tv/         mastarjakten.pptx (för TV:n)
#   utskrift_a4_x.._y../  allt korrigerat för den lokala A4-skrivaren
#   utskrift_a3_x.._y../  finalkort och knasregler korrigerade för A3-skrivaren
PAPER ?= a3
# Duplex-förskjutning av baksidan [mm], uppmätt med testsidan (lokal A4-skrivare 2026-12-30: -2.5, -3)
OFFSET_X ?= -2.5
OFFSET_Y ?= -3
OFFSET = --offset-x $(OFFSET_X) --offset-y $(OFFSET_Y)
# A3-skrivaren, uppmätt 2026-12-31: 1, 2.5
A3_OFFSET_X ?= 1
A3_OFFSET_Y ?= 2.5
OFFSET_A3 = --offset-x $(A3_OFFSET_X) --offset-y $(A3_OFFSET_Y)
OFFSET_FOR = $(if $(filter a3,$(1)),$(OFFSET_A3),$(OFFSET))
DOCS = info uppgifter topplista knasregler knasregler-a3 start
DOCDIR = .
CARDDIR = build/finalkort
TESTDIR = build/testsida
TVDIR = build/tv
PRINTDIR = build/utskrift_a4_x$(OFFSET_X)_y$(OFFSET_Y)
PRINTDIR_A3 = build/utskrift_a3_x$(A3_OFFSET_X)_y$(A3_OFFSET_Y)
LATEX = latexmk -pdf -interaction=nonstopmode -quiet -outdir=$(DOCDIR)

all: docs
	$(MAKE) tokens PAPER=a4
	$(MAKE) tokens PAPER=a3
	$(MAKE) tokens-poker

docs:
	$(LATEX) $(addsuffix .tex,$(DOCS))
	latexmk -c -quiet -outdir=$(DOCDIR) $(addsuffix .tex,$(DOCS))
	rm -f $(DOCDIR)/*.nav $(DOCDIR)/*.snm $(DOCDIR)/*.vrb
	# Översiktsbilden (sida 2) som A3-affisch
	pdfjam --quiet --a3paper --landscape --outfile $(DOCDIR)/oversikt-a3.pdf $(DOCDIR)/info.pdf 2

tokens:
	python tokens.py --paper $(PAPER) $(call OFFSET_FOR,$(PAPER)) --outdir $(CARDDIR)/$(PAPER)

# Finalkort i pokerformat (som knasreglerna), A4 och A3
tokens-poker:
	python tokens.py --poker --paper a4 $(OFFSET) --outdir $(CARDDIR)/a4_poker
	python tokens.py --poker --paper a3 $(OFFSET_A3) --outdir $(CARDDIR)/a3_poker

# Andra rutnät i egna mappar (standard är 6x5 med newyear36: 6 av 8 uppdrag x 5 kort).
# newyear = de ursprungliga 28 nyårssymbolerna (5x5), newyear36 = 8 till
# $(call grid,set,kolumner,rader)
define grid
	python tokens.py --set $(1) --cols $(2) --rows $(3) --paper a4 $(OFFSET) --outdir $(CARDDIR)/$(2)x$(3)/a4
	python tokens.py --set $(1) --cols $(2) --rows $(3) --paper a3 $(OFFSET_A3) --outdir $(CARDDIR)/$(2)x$(3)/a3
	python tokens.py --set $(1) --cols $(2) --rows $(3) --poker --paper a4 $(OFFSET) --outdir $(CARDDIR)/$(2)x$(3)/a4_poker
	python tokens.py --set $(1) --cols $(2) --rows $(3) --poker --paper a3 $(OFFSET_A3) --outdir $(CARDDIR)/$(2)x$(3)/a3_poker
endef
tokens-5x5:
	$(call grid,newyear,5,5)
tokens-6x6:
	$(call grid,newyear36,6,6)

# Testsidor för dubbelsidig utskrift, A4 och A3
calibrate:
	python tokens.py --calibrate --paper a4 --outdir $(TESTDIR)
	python tokens.py --calibrate --paper a3 --outdir $(TESTDIR)

calibrate-check:
	python tokens.py --calibrate --paper $(PAPER) $(call OFFSET_FOR,$(PAPER)) --outdir $(TESTDIR)

# Allt korrigerat för den lokala A4-skrivaren i en egen mapp
print-a4: docs
	python tokens.py --paper a4 $(OFFSET) --outdir $(PRINTDIR)
	python tokens.py --poker --paper a4 $(OFFSET) --outdir $(PRINTDIR)
	python tokens.py --calibrate --paper a4 $(OFFSET) --outdir $(PRINTDIR)
	cp $(DOCDIR)/knasregler.pdf $(PRINTDIR)/

# Finalkort korrigerade för A3-skrivaren i en egen mapp
print-a3: docs
	python tokens.py --paper a3 $(OFFSET_A3) --outdir $(PRINTDIR_A3)
	python tokens.py --poker --paper a3 $(OFFSET_A3) --outdir $(PRINTDIR_A3)
	python tokens.py --calibrate --paper a3 $(OFFSET_A3) --outdir $(PRINTDIR_A3)
	cp $(DOCDIR)/knasregler-a3.pdf $(DOCDIR)/oversikt-a3.pdf $(PRINTDIR_A3)/

# För TV:n: pptx att ladda upp till Google Drive och casta från Google Presentationer
# (samma som ~/bin/pdf_to_google.sh; pdf2pptx kräver python 3.10)
phone: docs
	mkdir -p $(TVDIR)
	uvx --python 3.10 pdf2pptx $(DOCDIR)/info.pdf --output $(TVDIR)/mastarjakten.pptx

clean:
	rm -rf build

.PHONY: all docs tokens tokens-poker tokens-5x5 tokens-6x6 calibrate calibrate-check print-a4 print-a3 phone clean
