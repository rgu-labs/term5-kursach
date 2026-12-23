;; -*- lexical-binding: t; -*-

(TeX-add-style-hook
 "appendix"
 (lambda ()
   (TeX-run-style-hooks
    "tex/generated/elo_points_rows")
   (LaTeX-add-labels
    "tab:appendix_points"))
 :latex)

