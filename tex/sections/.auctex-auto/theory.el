;; -*- lexical-binding: t; -*-

(TeX-add-style-hook
 "theory"
 (lambda ()
   (LaTeX-add-labels
    "sec:theory"
    "subsec:game_tree"
    "subsec:minimax"
    "eq:negamax"
    "subsec:alphabeta"
    "subsec:id_tt"
    "subsec:ordering"
    "subsec:quiescence"
    "subsec:pruning"
    "subsec:eval_theory"
    "eq:eval_linear"))
 :latex)

