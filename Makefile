# Makefile for kursach LaTeX document
# Builds build/kursach.pdf with xelatex

TEX = xelatex
BUILDDIR = build
SRCDIR = tex

SOURCES = $(SRCDIR)/kursach.tex \
          $(SRCDIR)/preamble.tex \
          $(SRCDIR)/titlepage.tex \
          $(SRCDIR)/sections/appendix.tex

.PHONY: all clean

all: $(BUILDDIR)/kursach.pdf

$(BUILDDIR)/kursach.pdf: $(SOURCES)
	@mkdir -p $(BUILDDIR)
	$(TEX) -interaction=nonstopmode -halt-on-error -output-directory=$(BUILDDIR) $(SRCDIR)/kursach.tex
	$(TEX) -interaction=nonstopmode -halt-on-error -output-directory=$(BUILDDIR) $(SRCDIR)/kursach.tex

clean:
	rm -rf $(BUILDDIR)
