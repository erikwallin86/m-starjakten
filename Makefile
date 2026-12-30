# Bygg allt som ska visas och skrivas ut: make
# Finalkort på A4 i stället: make PAPER=a4
PAPER ?= a3
DOCS = info uppgifter topplista knasregler start

all: docs tokens

docs:
	latexmk -pdf -interaction=nonstopmode -quiet $(addsuffix .tex,$(DOCS))

tokens:
	python tokens.py --paper $(PAPER)

calibrate:
	python tokens.py --calibrate --paper $(PAPER)

clean:
	latexmk -C $(addsuffix .tex,$(DOCS))
	rm -rf build

.PHONY: all docs tokens calibrate clean
