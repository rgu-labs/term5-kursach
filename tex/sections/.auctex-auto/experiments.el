;; -*- lexical-binding: t; -*-

(TeX-add-style-hook
 "experiments"
 (lambda ()
   (LaTeX-add-labels
    "sec:experiments"
    "subsec:exp_setup"
    "tab:experiment_setup"
    "subsec:exp_adaptive"
    "subsec:exp_stats"
    "eq:elo_prob"
    "subsec:exp_results"
    "tab:elo_summary"
    "fig:elo_curves"
    "fig:elo_convergence"
    "subsec:exp_discussion"))
 :latex)

