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

calibrate:
	python tokens.py --calibrate --paper $(PAPER)

calibrate-check:
	python tokens.py --calibrate --paper $(PAPER) $(OFFSET)

clean:
	latexmk -C $(addsuffix .tex,$(DOCS))
	rm -rf build

.PHONY: all docs tokens calibrate calibrate-check clean
