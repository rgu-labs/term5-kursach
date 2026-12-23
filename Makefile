# Makefile for kursach LaTeX document
# Builds build/kursach.pdf with xelatex (minted needs shell-escape)

TEX = xelatex
BUILDDIR = build
SRCDIR = tex

SOURCES = $(SRCDIR)/kursach.tex \
          $(SRCDIR)/preamble.tex \
          $(SRCDIR)/titlepage.tex \
          $(wildcard $(SRCDIR)/sections/*.tex) \
          $(wildcard $(SRCDIR)/generated/*.tex) \
          $(wildcard $(SRCDIR)/assets/*.pdf)

.PHONY: all assets clean update-elo copy-pdf

all: $(BUILDDIR)/kursach.pdf copy-pdf

$(BUILDDIR)/kursach.pdf: $(SOURCES)
	@mkdir -p $(BUILDDIR)
	$(TEX) -shell-escape -interaction=nonstopmode -halt-on-error -output-directory=$(BUILDDIR) $(SRCDIR)/kursach.tex

copy-pdf: $(BUILDDIR)/kursach.pdf
	@mkdir -p target
	cp $(BUILDDIR)/kursach.pdf target/kursach.pdf
	$(TEX) -shell-escape -interaction=nonstopmode -halt-on-error -output-directory=$(BUILDDIR) $(SRCDIR)/kursach.tex
	$(TEX) -shell-escape -interaction=nonstopmode -halt-on-error -output-directory=$(BUILDDIR) $(SRCDIR)/kursach.tex

assets: update-elo
	dot -Tpdf $(SRCDIR)/assets/architecture.dot -o $(SRCDIR)/assets/architecture.pdf

# Update numbers, table, and plots from the BetaChess match data.
# The path to summary.json can be overridden: make update-elo SUMMARY=...
SUMMARY ?= $(HOME)/dev/chess/matches/elo-search/summary.json
STC_TARGET ?= 10
LTC_TARGET ?= 15
update-elo:
	python3 scripts/update_elo.py --summary "$(SUMMARY)" \
		--stc-target "$(STC_TARGET)" --ltc-target "$(LTC_TARGET)"

clean:
	rm -rf $(BUILDDIR)
