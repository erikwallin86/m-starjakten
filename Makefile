# Bygg allt som ska visas och skrivas ut: make
# Utdata hamnar i build/:
#   dokument/   info, uppgifter, topplista, knasregler, start
#   finalkort/  <papper>[_poker]/  finalkort + facit per lag
#   testsida/   testsidor för dubbelsidig utskrift
#   tv/         png/, jpg/, mastarjakten.pptx (för TV:n)
#   utskrift_a4_x.._y../  allt korrigerat för den lokala A4-skrivaren
PAPER ?= a3
# Duplex-förskjutning av baksidan [mm], uppmätt med testsidan (lokal A4-skrivare 2026-12-30: -2.5, -3)
OFFSET_X ?= -2.5
OFFSET_Y ?= -3
OFFSET = --offset-x $(OFFSET_X) --offset-y $(OFFSET_Y)
# A3-skrivaren är inte uppmätt än
A3_OFFSET_X ?= 0
A3_OFFSET_Y ?= 0
OFFSET_A3 = --offset-x $(A3_OFFSET_X) --offset-y $(A3_OFFSET_Y)
OFFSET_FOR = $(if $(filter a3,$(1)),$(OFFSET_A3),$(OFFSET))
DOCS = info uppgifter topplista knasregler start
DOCDIR = build/dokument
CARDDIR = build/finalkort
TESTDIR = build/testsida
TVDIR = build/tv
PRINTDIR = build/utskrift_a4_x$(OFFSET_X)_y$(OFFSET_Y)
LATEX = latexmk -pdf -interaction=nonstopmode -quiet -outdir=$(DOCDIR)

all: docs
	$(MAKE) tokens PAPER=a4
	$(MAKE) tokens PAPER=a3
	$(MAKE) tokens-poker

docs:
	$(LATEX) $(addsuffix .tex,$(DOCS))
	latexmk -c -quiet -outdir=$(DOCDIR) $(addsuffix .tex,$(DOCS))
	rm -f $(DOCDIR)/*.nav $(DOCDIR)/*.snm $(DOCDIR)/*.vrb

tokens:
	python tokens.py --paper $(PAPER) $(call OFFSET_FOR,$(PAPER)) --outdir $(CARDDIR)/$(PAPER)

# Finalkort i pokerformat (som knasreglerna), A4 och A3
tokens-poker:
	python tokens.py --poker --paper a4 $(OFFSET) --outdir $(CARDDIR)/a4_poker
	python tokens.py --poker --paper a3 $(OFFSET_A3) --outdir $(CARDDIR)/a3_poker

calibrate:
	python tokens.py --calibrate --paper $(PAPER) --outdir $(TESTDIR)

calibrate-check:
	python tokens.py --calibrate --paper $(PAPER) $(call OFFSET_FOR,$(PAPER)) --outdir $(TESTDIR)

# Allt korrigerat för den lokala A4-skrivaren i en egen mapp
print-a4: docs
	python tokens.py --paper a4 $(OFFSET) --outdir $(PRINTDIR)
	python tokens.py --poker --paper a4 $(OFFSET) --outdir $(PRINTDIR)
	python tokens.py --calibrate --paper a4 $(OFFSET) --outdir $(PRINTDIR)
	cp $(DOCDIR)/knasregler.pdf $(PRINTDIR)/

# TV-bilder: info.pdf som PNG i 1920x1080 (för Google Foto/USB-sticka)
png: docs
	mkdir -p $(TVDIR)/png
	rm -f $(TVDIR)/png/*.png
	pdftoppm -png -scale-to-x 1920 -scale-to-y 1080 $(DOCDIR)/info.pdf $(TVDIR)/png/mastarjakten

# För telefonen: pptx (Google Presentationer) + jpg med datum i rätt ordning (Google Foto)
# pptx: samma som ~/bin/pdf_to_google.sh (pdf2pptx kräver python 3.10)
phone: png
	uvx --python 3.10 pdf2pptx $(DOCDIR)/info.pdf --output $(TVDIR)/mastarjakten.pptx
	uv run --with pillow dated_jpgs.py

clean:
	rm -rf build

.PHONY: all docs tokens tokens-poker calibrate calibrate-check print-a4 png phone clean
