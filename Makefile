# Bygg allt som ska visas och skrivas ut: make
# Finalkort på A4 i stället: make PAPER=a4
PAPER ?= a3
# Duplex-förskjutning av baksidan [mm], uppmätt med testsidan (lokal A4-skrivare 2026-12-30: -2.5, -3)
OFFSET_X ?= -2.5
OFFSET_Y ?= -3
OFFSET = --offset-x $(OFFSET_X) --offset-y $(OFFSET_Y)
DOCS = info uppgifter topplista knasregler start

all: docs tokens

docs:
	latexmk -pdf -interaction=nonstopmode -quiet $(addsuffix .tex,$(DOCS))

tokens:
	python tokens.py --paper $(PAPER) $(OFFSET)

# Finalkort i pokerformat (som knasreglerna), A4 och A3
tokens-poker:
	python tokens.py --poker --paper a4 $(OFFSET)
	python tokens.py --poker --paper a3 $(OFFSET)

calibrate:
	python tokens.py --calibrate --paper $(PAPER)

# Allt korrigerat för den lokala A4-skrivaren i en egen mapp
PRINTDIR = build/a4_x$(OFFSET_X)_y$(OFFSET_Y)
print-a4:
	python tokens.py --paper a4 $(OFFSET) --outdir $(PRINTDIR)
	python tokens.py --poker --paper a4 $(OFFSET) --outdir $(PRINTDIR)
	python tokens.py --calibrate --paper a4 $(OFFSET) --outdir $(PRINTDIR)
	latexmk -pdf -interaction=nonstopmode -quiet knasregler.tex
	cp knasregler.pdf $(PRINTDIR)/
	rm -f $(PRINTDIR)/*.aux $(PRINTDIR)/*.log $(PRINTDIR)/*.tex

# TV-bilder: info.pdf som PNG i 1920x1080 (för Google Foto/USB-sticka)
png: docs
	mkdir -p build/info_png
	rm -f build/info_png/*.png
	pdftoppm -png -scale-to-x 1920 -scale-to-y 1080 info.pdf build/info_png/mastarjakten

# För telefonen: pptx (Google Presentationer) + jpg med datum i rätt ordning (Google Foto)
# pptx: samma som ~/bin/pdf_to_google.sh (pdf2pptx kräver python 3.10)
phone: png
	cd build && uvx --python 3.10 pdf2pptx ../info.pdf --output mastarjakten.pptx
	uv run --with pillow dated_jpgs.py

calibrate-check:
	python tokens.py --calibrate --paper $(PAPER) $(OFFSET)

clean:
	latexmk -C $(addsuffix .tex,$(DOCS))
	rm -rf build

.PHONY: all docs tokens tokens-poker calibrate calibrate-check print-a4 png phone clean
