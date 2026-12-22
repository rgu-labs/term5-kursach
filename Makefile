# Makefile for kursach LaTeX document
# Builds build/kursach.pdf with xelatex

TEX = xelatex
BUILDDIR = build
SRCDIR = tex

SOURCES = $(SRCDIR)/kursach.tex \
          $(SRCDIR)/preamble.tex \
          $(SRCDIR)/titlepage.tex \
          $(SRCDIR)/sections/intro.tex \
          $(SRCDIR)/sections/theory.tex \
          $(SRCDIR)/sections/practice.tex \
          $(SRCDIR)/sections/conclusion.tex \
          $(SRCDIR)/sections/references.tex \
          $(SRCDIR)/sections/appendix.tex

.PHONY: all clean

all: $(BUILDDIR)/kursach.pdf

$(BUILDDIR)/kursach.pdf: $(SOURCES)
	@mkdir -p $(BUILDDIR)
	$(TEX) -interaction=nonstopmode -halt-on-error -output-directory=$(BUILDDIR) $(SRCDIR)/kursach.tex
	$(TEX) -interaction=nonstopmode -halt-on-error -output-directory=$(BUILDDIR) $(SRCDIR)/kursach.tex

clean:
	rm -rf $(BUILDDIR)
