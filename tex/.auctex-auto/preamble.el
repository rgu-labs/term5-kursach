;; -*- lexical-binding: t; -*-

(TeX-add-style-hook
 "preamble"
 (lambda ()
   (TeX-add-to-alist 'LaTeX-provided-class-options
                     '(("extarticle" "14pt")))
   (TeX-add-to-alist 'LaTeX-provided-package-options
                     '(("amsmath" "") ("fontspec" "") ("graphicx" "") ("longtable" "") ("wrapfig" "") ("rotating" "") ("ulem" "normalem") ("capt-of" "") ("hyperref" "") ("amssymb" "") ("amsfonts" "") ("geometry" "") ("seqsplit" "") ("setspace" "") ("titlesec" "") ("caption" "labelsep=period") ("float" "") ("xcolor" "") ("booktabs" "") ("microtype" "") ("indentfirst" "") ("minted" "newfloat") ("fancyhdr" "") ("biblatex" "")))
   (add-to-list 'LaTeX-verbatim-environments-local "minted")
   (add-to-list 'LaTeX-verbatim-environments-local "VerbatimWrite")
   (add-to-list 'LaTeX-verbatim-environments-local "VerbEnv")
   (add-to-list 'LaTeX-verbatim-environments-local "SaveVerbatim")
   (add-to-list 'LaTeX-verbatim-environments-local "VerbatimOut")
   (add-to-list 'LaTeX-verbatim-environments-local "LVerbatim*")
   (add-to-list 'LaTeX-verbatim-environments-local "LVerbatim")
   (add-to-list 'LaTeX-verbatim-environments-local "BVerbatim*")
   (add-to-list 'LaTeX-verbatim-environments-local "BVerbatim")
   (add-to-list 'LaTeX-verbatim-environments-local "Verbatim*")
   (add-to-list 'LaTeX-verbatim-environments-local "Verbatim")
   (add-to-list 'LaTeX-verbatim-macros-with-braces-local "href")
   (add-to-list 'LaTeX-verbatim-macros-with-braces-local "hyperimage")
   (add-to-list 'LaTeX-verbatim-macros-with-braces-local "hyperbaseurl")
   (add-to-list 'LaTeX-verbatim-macros-with-braces-local "nolinkurl")
   (add-to-list 'LaTeX-verbatim-macros-with-braces-local "url")
   (add-to-list 'LaTeX-verbatim-macros-with-braces-local "path")
   (add-to-list 'LaTeX-verbatim-macros-with-braces-local "Verb")
   (add-to-list 'LaTeX-verbatim-macros-with-braces-local "Verb*")
   (add-to-list 'LaTeX-verbatim-macros-with-braces-local "EscVerb")
   (add-to-list 'LaTeX-verbatim-macros-with-braces-local "EscVerb*")
   (add-to-list 'LaTeX-verbatim-macros-with-delims-local "Verb*")
   (add-to-list 'LaTeX-verbatim-macros-with-delims-local "Verb")
   (add-to-list 'LaTeX-verbatim-macros-with-delims-local "path")
   (TeX-run-style-hooks
    "latex2e"
    "extarticle"
    "extarticle10"
    "amsmath"
    "fontspec"
    "graphicx"
    "longtable"
    "wrapfig"
    "rotating"
    "ulem"
    "capt-of"
    "hyperref"
    "amssymb"
    "amsfonts"
    "geometry"
    "seqsplit"
    "setspace"
    "titlesec"
    "caption"
    "float"
    "xcolor"
    "booktabs"
    "microtype"
    "indentfirst"
    "minted"
    "fancyhdr"
    "biblatex")
   (TeX-add-symbols
    '("texttt" 1))
   (LaTeX-add-fontspec-newfontcmds
    "codefont"
    "cyrillicfont"
    "cyrillicfontsf"
    "cyrillicfonttt")
   (LaTeX-add-caption-DeclareCaptions
    '("\\DeclareCaptionFont{captionfont}" "Font" "captionfont")))
 :latex)

