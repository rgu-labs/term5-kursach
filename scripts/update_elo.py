#!/usr/bin/env python3
"""Update Elo results, generated tables, and figures for the coursework.

Reads summary.json produced by scripts/find_elo.py in the BetaChess repository
and writes:
  - tex/generated/elo_macros.tex      (numbers substituted into the text);
  - tex/generated/elo_points_rows.tex (rows of the full appendix table);
  - tex/assets/elo_curves.pdf         (empirical points and logistic curves);
  - tex/assets/elo_convergence.pdf    (running Elo estimate vs. games played).

Usage from the term5-kursach repository root:
    python3 scripts/update_elo.py
    make
"""

from __future__ import annotations

import argparse
import json
import math
from datetime import datetime
from pathlib import Path
from statistics import NormalDist
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ELO_SCALE = 400.0
ELO_K = math.log(10.0) / ELO_SCALE


def logistic_p(opponent_elo: float, engine_elo: float) -> float:
    x = ELO_K * (engine_elo - opponent_elo)
    if x >= 0:
        return 1.0 / (1.0 + math.exp(-x))
    ex = math.exp(x)
    return ex / (1.0 + ex)


def observations_from_points(points: list[dict[str, Any]]) -> dict[str, dict[str, int]]:
    obs: dict[str, dict[str, int]] = {}
    for row in points:
        key = str(row["opponent_elo"])
        item = obs.setdefault(key, {"wins": 0, "draws": 0, "losses": 0})
        item["wins"] += int(row["wins"])
        item["draws"] += int(row["draws"])
        item["losses"] += int(row["losses"])
    return obs


def fit_observations(
    observations: dict[str, dict[str, int]],
    confidence: float = 0.95,
) -> dict[str, Any] | None:
    """Maximum-likelihood Elo estimate and profile-likelihood CI."""
    points: list[tuple[float, float, float]] = []
    for key, item in observations.items():
        w_eff = item["wins"] + 0.5 * item["draws"]
        l_eff = item["losses"] + 0.5 * item["draws"]
        if w_eff + l_eff > 0:
            points.append((float(key), w_eff, l_eff))
    if not points:
        return None

    def nll(engine_elo: float) -> float:
        value = 0.0
        for opponent, w_eff, l_eff in points:
            p = min(max(logistic_p(opponent, engine_elo), 1e-15), 1.0 - 1e-15)
            if w_eff > 0:
                value -= w_eff * math.log(p)
            if l_eff > 0:
                value -= l_eff * math.log(1.0 - p)
        return value

    def gradient(engine_elo: float) -> float:
        value = 0.0
        for opponent, w_eff, l_eff in points:
            p = logistic_p(opponent, engine_elo)
            value += w_eff * (1.0 - p) - l_eff * p
        return value

    lo = min(p[0] for p in points) - 2000.0
    hi = max(p[0] for p in points) + 2000.0
    for _ in range(100):
        mid = (lo + hi) / 2.0
        if gradient(mid) > 0:
            lo = mid
        else:
            hi = mid
    elo = (lo + hi) / 2.0

    z = NormalDist().inv_cdf((1.0 + confidence) / 2.0)
    threshold = nll(elo) + z * z / 2.0

    def bound(direction: float) -> float | None:
        offset = 10.0
        probe = elo + direction * offset
        while nll(probe) < threshold and offset < 20000.0:
            offset *= 1.5
            probe = elo + direction * offset
        if nll(probe) < threshold:
            return None
        inside, outside = elo, probe
        for _ in range(80):
            mid = (inside + outside) / 2.0
            if nll(mid) < threshold:
                inside = mid
            else:
                outside = mid
        return (inside + outside) / 2.0

    ci_low = bound(-1.0)
    ci_high = bound(1.0)
    return {
        "elo": elo,
        "ci_low": ci_low,
        "ci_high": ci_high,
        "games": sum(o["wins"] + o["draws"] + o["losses"] for o in observations.values()),
    }


def fmt_dec(value: float | None, digits: int = 1, sign: bool = False) -> str:
    if value is None:
        return "--"
    text = f"{value:+.{digits}f}" if sign else f"{value:.{digits}f}"
    return text.replace(".", "{,}")


def fmt_int(value: int) -> str:
    return f"{value:,}".replace(",", r"\,")


def phase_totals(points: list[dict[str, Any]], phase: str) -> dict[str, int]:
    totals = {"wins": 0, "draws": 0, "losses": 0, "games": 0}
    for row in points:
        if row["phase"] != phase:
            continue
        for key in ("wins", "draws", "losses", "games"):
            totals[key] += int(row[key])
    return totals


def build_macros(
    summary: dict[str, Any],
    stc_target: float,
    ltc_target: float,
) -> tuple[str, dict[str, Any]]:
    confidence = float(summary.get("confidence", 0.95))
    fits = summary["fits"]
    points = summary["points"]
    blocks = summary["blocks"]
    info: dict[str, Any] = {"fits": fits, "confidence": confidence}

    generated = summary.get("generated_at", "")
    try:
        stamp = datetime.fromisoformat(generated.replace("Z", "+00:00"))
        generated_text = stamp.strftime("%d.%m.%Y, %H:%M UTC")
    except ValueError:
        generated_text = generated

    lines = [
        "% Generated by scripts/update_elo.py; do not edit manually.",
    ]

    def add(name: str, value: str) -> None:
        lines.append(f"\\newcommand{{\\{name}}}{{{value}}}")

    add("EloGeneratedAt", generated_text)
    add("EloConfidence", f"{confidence * 100:.0f}\\%")
    add("EloGamesTotal", fmt_int(int(summary.get("games_total", 0))))

    labels = {"stc": "Stc", "ltc": "Ltc"}
    targets = {"stc": stc_target, "ltc": ltc_target}
    for prefix in labels.values():
        lines.append(f"\\newif\\ifElo{prefix}TargetReached")
    for phase, prefix in labels.items():
        fit = fits.get(phase)
        if not fit or fit.get("elo") is None:
            for suffix in (
                "Elo", "CILow", "CIHigh", "HalfWidth", "Games", "Wins", "Draws",
                "Losses", "Score", "Target", "Status", "Blocks",
            ):
                add(f"Elo{prefix}{suffix}", "--")
            lines.append(f"\\Elo{prefix}TargetReachedfalse")
            continue
        half = float(fit["half_width"])
        target = targets[phase]
        achieved = half <= target
        totals = phase_totals(points, phase)
        score = (totals["wins"] + 0.5 * totals["draws"]) / max(totals["games"], 1)
        phase_blocks = sum(1 for b in blocks if b.get("phase") == phase)
        info[phase] = {
            "elo": float(fit["elo"]),
            "ci_low": float(fit["ci_low"]),
            "ci_high": float(fit["ci_high"]),
            "half_width": half,
            "target": target,
            "achieved": achieved,
            "games": int(fit["games"]),
            "totals": totals,
        }
        add(f"Elo{prefix}Elo", fmt_dec(fit["elo"], 1))
        add(f"Elo{prefix}CILow", fmt_dec(fit["ci_low"], 1))
        add(f"Elo{prefix}CIHigh", fmt_dec(fit["ci_high"], 1))
        add(f"Elo{prefix}HalfWidth", fmt_dec(half, 1))
        add(f"Elo{prefix}Games", fmt_int(int(fit["games"])))
        add(f"Elo{prefix}Wins", fmt_int(totals["wins"]))
        add(f"Elo{prefix}Draws", fmt_int(totals["draws"]))
        add(f"Elo{prefix}Losses", fmt_int(totals["losses"]))
        add(f"Elo{prefix}Score", fmt_dec(score, 3))
        add(f"Elo{prefix}Target", fmt_dec(target, 1))
        status = (
            "целевая полуширина достигнута"
            if achieved
            else "серия продолжается, оценка предварительная"
        )
        add(f"Elo{prefix}Status", status)
        lines.append(
            f"\\Elo{prefix}TargetReached{'true' if achieved else 'false'}"
        )
        add(f"Elo{prefix}Blocks", fmt_int(phase_blocks))

    stc_fit = info.get("stc")
    ltc_fit = info.get("ltc")
    if stc_fit and ltc_fit:
        diff = ltc_fit["elo"] - stc_fit["elo"]
        add("EloDiffLtcMinusStc", fmt_dec(diff, 1, sign=True))
    else:
        add("EloDiffLtcMinusStc", "--")

    return "\n".join(lines) + "\n", info


def build_points_rows(points: list[dict[str, Any]]) -> str:
    lines = ["% Generated by scripts/update_elo.py; do not edit manually."]
    order = {"stc": 0, "ltc": 1}
    sorted_points = sorted(
        points, key=lambda row: (order.get(row["phase"], 9), float(row["opponent_elo"]))
    )
    for row in sorted_points:
        label = "STC" if row["phase"] == "stc" else "LTC"
        lines.append(
            " & ".join(
                [
                    label,
                    f"{float(row['opponent_elo']):.0f}",
                    str(int(row["games"])),
                    str(int(row["wins"])),
                    str(int(row["draws"])),
                    str(int(row["losses"])),
                    fmt_dec(float(row["score"]), 3),
                ]
            )
            + r" \\"
        )
    return "\n".join(lines) + "\n"


def configure_matplotlib() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "axes.titlesize": 10.5,
            "axes.labelsize": 9,
            "legend.fontsize": 7.6,
            "xtick.labelsize": 8,
            "ytick.labelsize": 8,
            "axes.grid": True,
            "grid.alpha": 0.3,
            "grid.linewidth": 0.6,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "savefig.bbox": "tight",
            "pdf.fonttype": 42,
        }
    )


def plot_curves(
    summary: dict[str, Any],
    info: dict[str, Any],
    out_path: Path,
) -> None:
    configure_matplotlib()
    points = summary["points"]
    confidence = float(summary.get("confidence", 0.95))
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.1), constrained_layout=True)

    settings = {
        "stc": ("#1f5fa8", "STC (10+0,1 с)"),
        "ltc": ("#c23b22", "LTC (60+0,6 с)"),
    }
    for ax, (phase, (color, title)) in zip(axes, settings.items()):
        fit = info.get(phase)
        if not fit:
            ax.set_axis_off()
            continue
        rows = sorted(
            (row for row in points if row["phase"] == phase),
            key=lambda row: float(row["opponent_elo"]),
        )
        x = [float(row["opponent_elo"]) for row in rows]
        y = [float(row["score"]) for row in rows]
        y_low = [float(row["score_ci_low"]) for row in rows]
        y_high = [float(row["score_ci_high"]) for row in rows]
        games = [int(row["games"]) for row in rows]
        yerr = [
            [max(0.0, yv - yl) for yv, yl in zip(y, y_low)],
            [max(0.0, yh - yv) for yv, yh in zip(y, y_high)],
        ]
        sizes = [22.0 + 0.25 * min(g, 400) for g in games]

        lo = min(min(x), fit["ci_low"]) - 12.0
        hi = max(max(x), fit["ci_high"]) + 12.0
        grid = [lo + (hi - lo) * i / 240.0 for i in range(241)]
        p_fit = [logistic_p(opp, fit["elo"]) for opp in grid]
        p_low = [logistic_p(opp, fit["ci_low"]) for opp in grid]
        p_high = [logistic_p(opp, fit["ci_high"]) for opp in grid]

        ax.fill_between(
            grid, p_low, p_high, color=color, alpha=0.16,
            label="95 % ДИ рейтинга",
        )
        ax.plot(grid, p_fit, color=color, linewidth=1.9, label="Логистическая модель")
        ax.errorbar(
            x, y, yerr=yerr, fmt="none", ecolor=color, elinewidth=0.9,
            capsize=2, alpha=0.55,
        )
        ax.scatter(
            x, y, s=sizes, color=color, edgecolors="white", linewidths=0.5,
            alpha=0.8, zorder=3, label="Эмпирические точки",
        )
        ax.axhline(0.5, color="#555555", linestyle=":", linewidth=0.9)
        ax.axvline(fit["elo"], color=color, linestyle="--", linewidth=0.9, alpha=0.65)

        provisional = "" if fit["achieved"] else "\n(предварительные данные)"
        ax.text(
            0.03, 0.97,
            f"R = {fit['elo']:.1f}\n"
            f"95 % ДИ: [{fit['ci_low']:.1f}; {fit['ci_high']:.1f}]\n"
            f"N = {fit['games']} партий" + provisional,
            transform=ax.transAxes, va="top", ha="left", fontsize=8,
            bbox={"boxstyle": "round,pad=0.3", "facecolor": "white", "alpha": 0.85,
                  "edgecolor": "#bbbbbb", "linewidth": 0.6},
        )
        ax.set_title(title)
        ax.set_xlabel("Рейтинг Эло соперника (Stockfish, UCI_Elo)")
        ax.set_ylabel("Доля очков BetaChess")
        ax.set_xlim(lo, hi)
        ax.set_ylim(0.0, 1.0)
        ax.legend(loc="lower right", framealpha=0.9)

    fig.savefig(out_path)
    plt.close(fig)


def plot_convergence(
    summary: dict[str, Any],
    info: dict[str, Any],
    out_path: Path,
) -> None:
    configure_matplotlib()
    blocks = summary["blocks"]
    confidence = float(summary.get("confidence", 0.95))
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 3.8), constrained_layout=True)
    settings = {
        "stc": ("#1f5fa8", "STC: сходимость оценки"),
        "ltc": ("#c23b22", "LTC: сходимость оценки"),
    }
    for ax, (phase, (color, title)) in zip(axes, settings.items()):
        fit = info.get(phase)
        if not fit:
            ax.set_axis_off()
            continue
        phase_blocks = sorted(
            (b for b in blocks if b.get("phase") == phase),
            key=lambda b: int(b.get("block", 0)),
        )
        observations: dict[str, dict[str, int]] = {}
        xs: list[int] = [0]
        ys: list[float] = []
        lows: list[float] = []
        highs: list[float] = []
        games_total = 0
        for block in phase_blocks:
            key = str(int(block["elo"]))
            entry = observations.setdefault(key, {"wins": 0, "draws": 0, "losses": 0})
            entry["wins"] += int(block["wins"])
            entry["draws"] += int(block["draws"])
            entry["losses"] += int(block["losses"])
            games_total += int(block["games"])
            step = fit_observations(observations, confidence)
            if step is None or step["ci_low"] is None or step["ci_high"] is None:
                continue
            xs.append(games_total)
            ys.append(step["elo"])
            lows.append(step["ci_low"])
            highs.append(step["ci_high"])

        # The initial point (0 games) is not needed on the plot.
        xs, ys, lows, highs = xs[1:], ys, lows, highs
        if not xs:
            ax.set_axis_off()
            continue
        ax.fill_between(xs, lows, highs, color=color, alpha=0.16, label="95 % ДИ")
        ax.plot(xs, ys, color=color, linewidth=1.7, label="МП-оценка по накопленным партиям")
        ax.axhline(fit["elo"], color="#333333", linestyle="--", linewidth=1.0,
                   label="Итоговая МП-оценка")
        ax.set_xlim(0, max(xs) * 1.02)
        ax.set_title(title)
        ax.set_xlabel("Число партий в фазе")
        ax.set_ylabel("Оценка Эло BetaChess")
        ax.legend(loc="upper right", framealpha=0.9)

    fig.savefig(out_path)
    plt.close(fig)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--summary",
        default="~/dev/chess/matches/elo-search/summary.json",
        help="path to summary.json produced by scripts/find_elo.py",
    )
    parser.add_argument("--tex-dir", default="tex", help="LaTeX source directory")
    parser.add_argument("--stc-target", type=float, default=10.0)
    parser.add_argument("--ltc-target", type=float, default=15.0)
    # Keep target values in sync with the find_elo.py runs and the coursework text.
    args = parser.parse_args()

    summary_path = Path(args.summary).expanduser().resolve()
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    tex_dir = Path(args.tex_dir).resolve()
    generated_dir = tex_dir / "generated"
    assets_dir = tex_dir / "assets"
    generated_dir.mkdir(parents=True, exist_ok=True)
    assets_dir.mkdir(parents=True, exist_ok=True)

    macros, info = build_macros(summary, args.stc_target, args.ltc_target)
    (generated_dir / "elo_macros.tex").write_text(macros, encoding="utf-8")
    rows = build_points_rows(summary["points"])
    (generated_dir / "elo_points_rows.tex").write_text(rows, encoding="utf-8")
    plot_curves(summary, info, assets_dir / "elo_curves.pdf")
    plot_convergence(summary, info, assets_dir / "elo_convergence.pdf")

    print(f"Data: {summary_path}")
    for phase in ("stc", "ltc"):
        item = info.get(phase)
        if not item:
            print(f"  {phase}: no data")
            continue
        status = "target reached" if item["achieved"] else "preliminary"
        print(
            f"  {phase}: Elo={item['elo']:.1f} "
            f"[{item['ci_low']:.1f}; {item['ci_high']:.1f}], "
            f"games={item['games']}, {status}"
        )
    print(f"Updated: {generated_dir}/elo_macros.tex, elo_points_rows.tex, "
          f"{assets_dir}/elo_curves.pdf, elo_convergence.pdf")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
