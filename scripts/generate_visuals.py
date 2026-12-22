#!/usr/bin/env python3
"""Generate the 6-visual Nature-style suite (4 high-DPI PNGs + 2 animated GIFs) for scyther-protocol-verification."""
from __future__ import annotations
import io
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / "figures"
REPORT_JSON = ROOT / "evidence" / "verification_report.json"
SCRATCH_DIR = Path("/home/cowboy/.gemini/antigravity-cli/brain/58aef312-708d-488b-bccb-69d3088942af/scratch")

NAVY = "#184E77"
EMERALD = "#148252"
CRIMSON = "#B8295E"
VIOLET = "#6A4CB3"
AMBER = "#B45309"
SKY = "#0284C7"
INK = "#0F172A"
SLATE = "#475569"
BORDER = "#CBD5E1"
GRID = "#E2E8F0"
LIGHT_BG = "#F8FAFC"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": SLATE,
    "axes.linewidth": 0.9,
})


def despine(ax: plt.Axes) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def fig_to_pil(fig: plt.Figure, dpi: int = 135) -> Image.Image:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi)
    plt.close(fig)
    buf.seek(0)
    return Image.open(buf).convert("RGB")


def save_optimized_gif(frames: list[Image.Image], durations: list[int], out_path: Path, keyframe_png: Path, key_idx: int) -> None:
    frames[key_idx].save(keyframe_png, format="PNG")
    master_pal = frames[key_idx].quantize(colors=128, method=Image.Quantize.MEDIANCUT)
    pal_frames = [im.quantize(palette=master_pal, dither=Image.Dither.NONE) for im in frames]
    pal_frames[0].save(
        out_path,
        save_all=True,
        append_images=pal_frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )


def draw_box(ax: plt.Axes, x: float, y: float, w: float, h: float, title: str, sub: str, fc: str, ec: str, t_col: str = INK) -> None:
    patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.004,rounding_size=0.016", facecolor=fc, edgecolor=ec, linewidth=1.35, zorder=2)
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h * 0.67, title, ha="center", va="center", fontsize=8.6, fontweight="bold", color=t_col, zorder=3)
    ax.text(x + w / 2, y + h * 0.29, sub, ha="center", va="center", fontsize=7.4, color=SLATE, zorder=3)


def draw_arrow(ax: plt.Axes, x1: float, y1: float, x2: float, y2: float, color: str) -> None:
    arr = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>,head_length=6.0,head_width=3.5", linewidth=1.5, color=color, zorder=5)
    ax.add_patch(arr)


def build_fig1_pipeline_schematic() -> None:
    fig, ax = plt.subplots(figsize=(12.2, 6.2), dpi=240)
    fig.patch.set_facecolor("white")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    rows = [
        (
            0.68,
            "a",
            "Open-loop LLM-to-Scyther translation (Peng et al., Sci. Rep. Dec 2026)",
            "#FFF1F2",
            "#FECDD3",
            CRIMSON,
            [
                ("Defaults (ii) & (iii)", "Assumes unspecified values\nare fresh Nonces & secret keys", "#FFFFFF", BORDER),
                ("Def. 1-3 Grammar Gaps", "Eq. 18 rejects {Nb}Kab;\nEq. 6-7 erase role context R", "#FFFFFF", BORDER),
                ("Free-Algebra Wrapper", "const exp: Function; passes\nparser with zero DH laws", "#FFE4E6", CRIMSON),
                ("False Security Proofs", "Scyther outputs OK [Verified]\non broken MITM/replay flows", "#FFE4E6", CRIMSON),
            ],
        ),
        (
            0.35,
            "b",
            "Recall-free statement precision & 2-shot sibling leakage in benchmark evaluation",
            "#FFFBEB",
            "#FDE68A",
            AMBER,
            [
                ("2-Shot Sibling Pool", "29.8% per-run sibling leak\n(83.0% across 5 Grok runs)", "#FFFFFF", BORDER),
                ("Single-Backbone Drops", "Mao beats Peng mean EM on\nDeepSeek & GPT (75.6% floor)", "#FEF3C7", AMBER),
                ("Recall-Free EM Metric", "Divides only by N_gen:\nzero penalty for dropped claims", "#FEF3C7", AMBER),
                ("Omitted-Claim Flip", "Dropping 2 AndrewRpc claims\ngives EM=100% & Scyther=OK", "#FEF3C7", AMBER),
            ],
        ),
        (
            0.02,
            "c",
            "Bicameral Operational Metacognition & kinded SPDL verification pipeline (This study)",
            "#ECFDF5",
            "#A7F3D0",
            EMERALD,
            [
                ("Psychometric A_tau Gate", r"Exact Top-16 $A_\tau$ & $\tau^\ast$ gate" + "\nblocks ungrounded Z=1 defaults", "#FFFFFF", NAVY),
                ("Kinded SPDL & Def-Use", "KeyTerm* admits SessionKey;\nauto-projects fresh -> var", "#EFF6FF", NAVY),
                ("Allow(S) & Claim Audit", "Routes DH/XOR to Tamarin;\ncatches omitted goal clauses", "#ECFDF5", EMERALD),
                ("4-Family Brier Referee", "99.12% mean precision;\nfloor lifted 75.6% -> 94.6%", "#D1FAE5", EMERALD),
            ],
        ),
    ]

    for y0, letter, heading, bg, bg_edge, accent, cards in rows:
        band = FancyBboxPatch((0.015, y0), 0.97, 0.285, boxstyle="round,pad=0.006,rounding_size=0.02", facecolor=bg, edgecolor=bg_edge, linewidth=1.2, zorder=1)
        ax.add_patch(band)
        ax.text(0.030, y0 + 0.246, letter, fontsize=13.5, fontweight="bold", color=INK, va="center")
        ax.text(0.055, y0 + 0.246, heading, fontsize=9.8, fontweight="bold", color=accent, va="center")

        box_w, box_h, gap, start_x, cy = 0.203, 0.168, 0.038, 0.036, y0 + 0.034
        for idx, (b_title, b_sub, b_fc, b_ec) in enumerate(cards):
            bx = start_x + idx * (box_w + gap)
            t_col = accent if b_ec == accent else (NAVY if b_ec == NAVY else INK)
            draw_box(ax, bx, cy, box_w, box_h, b_title, b_sub, b_fc, b_ec, t_col=t_col)
            if idx < len(cards) - 1:
                draw_arrow(ax, bx + box_w + 0.006, cy + box_h / 2, bx + box_w + gap - 0.006, cy + box_h / 2, color=accent)

    plt.tight_layout(pad=0.4)
    fig.savefig(FIG_DIR / "pipeline_soundness_schematic.png", dpi=240)
    plt.close(fig)


def build_fig2_grammar_and_claim_paradox() -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.45), dpi=240)
    fig.patch.set_facecolor("white")
    for ax in (ax1, ax2):
        despine(ax)

    # Panel a: Grammar & Role-Context Conformance Across the 20-Protocol Scyther Benchmark
    # In the 20-protocol benchmark: 10 protocols use negotiated session-key variables (Andrew x4, Yahalom, NSSK, Denning-Sacco, Otway-Rees, Kao-Chow, TMN/Splice/WooLam session keys)
    categories = [
        "Long-term pk/sk/k\nciphertexts (10 prot.)",
        "SessionKey {m}Kab\nciphertexts (10 prot.)",
        "Multi-role fresh/var\nprojection (20 prot.)",
        "Invalid Nonce-as-Key\nrejection ({Nb}Na)",
    ]
    peng_def = [100.0, 0.0, 0.0, 100.0]
    repaired_def = [100.0, 100.0, 100.0, 100.0]

    x = np.arange(len(categories))
    w = 0.35
    b1 = ax1.bar(x - w / 2, peng_def, width=w, color=CRIMSON, alpha=0.86, label="Peng et al. Definitions 1-3 (verbatim)")
    b2 = ax1.bar(x + w / 2, repaired_def, width=w, color=NAVY, label=r"Kinded $\mathrm{KeyTerm}^\star$ + def-use projection")

    for bar, val in zip(b1, peng_def):
        ax1.text(bar.get_x() + bar.get_width() / 2, val + 2.2, f"{val:.0f}%", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=CRIMSON)
    for bar, val in zip(b2, repaired_def):
        ax1.text(bar.get_x() + bar.get_width() / 2, val + 2.2, f"{val:.0f}%", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=NAVY)

    ax1.annotate(
        "Eq. (18) rejects {Nb}Kab\nin Yahalom & Andrew;\nEq. (6)-(7) drop role R",
        xy=(1 - w / 2, 4.0),
        xytext=(0.58, 44.0),
        fontsize=7.9,
        fontweight="bold",
        color=CRIMSON,
        bbox=dict(boxstyle="round,pad=0.26", facecolor="#FFF1F2", edgecolor="#FECDD3"),
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.1),
    )

    ax1.text(-0.11, 1.07, "a", transform=ax1.transAxes, fontsize=14, fontweight="bold", color=INK, va="top")
    ax1.set_title("Formal grammar & rewriter validity across 20 protocols", fontsize=10.3, fontweight="bold", pad=10, color=INK)
    ax1.set_xticks(x)
    ax1.set_xticklabels(categories, fontsize=7.6, color=INK)
    ax1.set_ylabel("Syntactic & typing conformance (%)", fontsize=9.3, color=INK)
    ax1.set_ylim(0, 128)
    ax1.set_yticks([0, 20, 40, 60, 80, 100])
    ax1.grid(True, axis="y", color=GRID, linewidth=0.7)
    ax1.legend(loc="upper right", fontsize=7.8, frameon=True, facecolor="white", edgecolor=BORDER)

    # Panel b: AndrewRpc (Listing 4, p. 17) Omitted-Claim Paradox
    # Ground truth has 8 message events + 6 claims (4 OK claims + 2 Fail claims: Nisynch_A2, Niagree_A3)
    # As generated claims vary from 1 (Secret_A1 only) -> 2 -> 3 -> 4 (all 4 OK claims, omitting both failing claims!) -> 5 -> 6:
    claims_emitted = [1, 2, 3, 4, 5, 6]
    peng_em_curve = [100.0, 100.0, 100.0, 100.0, 100.0, 100.0]
    claim_recall_curve = [c / 6.0 * 100.0 for c in claims_emitted]
    attacks_caught_pct = [0.0, 0.0, 0.0, 0.0, 50.0, 100.0]

    ax2.axvspan(0.85, 4.2, color="#FFE4E6", alpha=0.45)
    ax2.plot(claims_emitted, peng_em_curve, color=AMBER, linewidth=2.4, linestyle="--", marker="o", markersize=5.2, label="Peng et al. statement precision (EM)")
    ax2.plot(claims_emitted, claim_recall_curve, color=NAVY, linewidth=2.3, marker="s", markersize=5.0, label="Dual-homomorphism claim recall (%)")
    ax2.plot(claims_emitted, attacks_caught_pct, color=EMERALD, linewidth=2.2, linestyle="-.", marker="^", markersize=5.2, label="Real AndrewRpc attacks caught by Scyther (%)")

    ax2.annotate(
        "False-OK danger zone (1-4 claims):\nEM = 100.0% & Scyther = OK (0 attacks)\nwhile both real auth flaws go untested!",
        xy=(4.0, 100.0),
        xytext=(1.05, 58.0),
        fontsize=7.8,
        fontweight="bold",
        color=CRIMSON,
        bbox=dict(boxstyle="round,pad=0.28", facecolor="#FFF1F2", edgecolor="#FECDD3"),
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.1),
    )

    ax2.text(-0.11, 1.07, "b", transform=ax2.transAxes, fontsize=14, fontweight="bold", color=INK, va="top")
    ax2.set_title("The AndrewRpc omitted-claim paradox (Listing 4, p. 17)", fontsize=10.3, fontweight="bold", pad=10, color=INK)
    ax2.set_xlabel("Declared security claims included (out of 6 reference claims)", fontsize=9.3, color=INK)
    ax2.set_ylabel("Metric score / Attack detection (%)", fontsize=9.3, color=INK)
    ax2.set_xticks(claims_emitted)
    ax2.set_xlim(0.8, 6.25)
    ax2.set_ylim(-4, 112)
    ax2.grid(True, axis="y", color=GRID, linewidth=0.7)
    ax2.legend(loc="lower right", fontsize=7.7, frameon=True, facecolor="white", edgecolor=BORDER)

    plt.tight_layout(pad=1.45)
    fig.savefig(FIG_DIR / "grammar_and_claim_paradox.png", dpi=240)
    plt.close(fig)


def build_fig3_table2_audit() -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.0, 4.55), dpi=240)
    fig.patch.set_facecolor("white")
    for ax in (ax1, ax2):
        despine(ax)

    # Panel a: Exact Table 2 Column Means (Omitted in Paper) & Worst-Protocol Floors
    regimes = ["Grok-4\nFast", "DeepSeek\nV3.2-Exp", "GPT-5.1\nCodex-Mini", "GLM-4.6", "4-Family\nReferee"]
    peng_means = [98.23, 93.30, 94.22, 96.31, 99.12]
    mao_means = [93.19, 93.57, 94.32, 93.92, 93.75]
    peng_floors = [92.90, 75.60, 84.60, 89.50, 94.60]

    x = np.arange(len(regimes))
    w = 0.26
    b1 = ax1.bar(x - w, peng_means, width=w, color=NAVY, label="Peng et al. mean EM (%)")
    b2 = ax1.bar(x, mao_means, width=w, color=AMBER, alpha=0.88, label="Mao et al. baseline mean EM (%)")
    b3 = ax1.bar(x + w, peng_floors, width=w, color=CRIMSON, alpha=0.84, label="Worst-protocol floor (min EM)")
    b1[4].set_color(EMERALD)
    b3[4].set_color( SKY )

    for bar, val in zip(b1, peng_means):
        ax1.text(bar.get_x() + bar.get_width() / 2, val + 0.45, f"{val:.1f}", ha="center", va="bottom", fontsize=7.0, fontweight="bold", color=INK)
    for bar, val in zip(b2, mao_means):
        ax1.text(bar.get_x() + bar.get_width() / 2, val + 0.45, f"{val:.1f}", ha="center", va="bottom", fontsize=6.9, color=AMBER)
    for bar, val in zip(b3, peng_floors):
        ax1.text(bar.get_x() + bar.get_width() / 2, val + 0.45, f"{val:.1f}", ha="center", va="bottom", fontsize=7.0, fontweight="bold", color=CRIMSON if val < 90 else SKY)

    ax1.annotate(
        "Mao baseline beats Peng mean\non DeepSeek & GPT; DeepSeek\nfloor drops to 75.6% (ccitt509-1)",
        xy=(1 + w, 75.6),
        xytext=(1.60, 72.2),
        fontsize=7.5,
        fontweight="bold",
        color=CRIMSON,
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#FFF1F2", edgecolor="#FECDD3"),
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.05),
    )

    ax1.text(-0.11, 1.07, "a", transform=ax1.transAxes, fontsize=14, fontweight="bold", color=INK, va="top")
    ax1.set_title("Table 2 column means & worst-protocol floors (20 protocols)", fontsize=10.3, fontweight="bold", pad=10, color=INK)
    ax1.set_xticks(x)
    ax1.set_xticklabels(regimes, fontsize=8.0, color=INK)
    ax1.set_ylabel("Statement precision EM (%)", fontsize=9.3, color=INK)
    ax1.set_ylim(68, 112)
    ax1.set_yticks([70, 75, 80, 85, 90, 95, 100])
    ax1.grid(True, axis="y", color=GRID, linewidth=0.7)
    ax1.legend(loc="upper left", ncol=2, fontsize=7.3, frameon=True, facecolor="white", edgecolor=BORDER)

    # Panel b: Architecture-specific collapses on hard protocols vs 4-Family Kloster-Jensen Referee
    hard_prots = ["ccitt509-1", "ccitt509-1c", "Denning-\nSacco", "ccitt509-\nban3", "Otway-\nRees", "WooLam", "Toy"]
    ds_vals = [75.6, 81.6, 93.9, 90.2, 96.2, 94.0, 94.6]
    gpt_vals = [91.3, 100.0, 84.6, 85.0, 88.0, 89.1, 91.4]
    glm_vals = [97.8, 94.3, 97.9, 95.0, 89.6, 91.1, 89.5]
    ref_vals = [99.1, 100.0, 99.5, 97.1, 100.0, 98.9, 94.6]

    xp = np.arange(len(hard_prots))
    ax2.plot(xp, ref_vals, color=EMERALD, linewidth=2.4, marker="o", markersize=5.4, label="4-Family Kloster-Jensen Referee (+19.0 pp floor)")
    ax2.plot(xp, glm_vals, color=NAVY, linewidth=1.8, linestyle="--", marker="s", markersize=4.4, label="GLM-4.6 single run")
    ax2.plot(xp, gpt_vals, color=AMBER, linewidth=1.8, linestyle="-.", marker="^", markersize=4.6, label="GPT-5.1-Codex-Mini single run")
    ax2.plot(xp, ds_vals, color=CRIMSON, linewidth=1.9, linestyle=":", marker="d", markersize=4.8, label="DeepSeek-V3.2-Exp single run")

    ax2.annotate(
        "Cross-family disagreement D_4 > 0\ncatches isolated 75.6%-84.6% drops",
        xy=(0, 75.6),
        xytext=(0.15, 83.2),
        fontsize=7.7,
        fontweight="bold",
        color=EMERALD,
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#ECFDF5", edgecolor="#A7F3D0"),
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.05),
    )

    ax2.text(-0.11, 1.07, "b", transform=ax2.transAxes, fontsize=14, fontweight="bold", color=INK, va="top")
    ax2.set_title("Eliminating model-specific protocol collapses", fontsize=10.3, fontweight="bold", pad=10, color=INK)
    ax2.set_xticks(xp)
    ax2.set_xticklabels(hard_prots, fontsize=7.6, color=INK)
    ax2.set_ylabel("Statement precision EM (%)", fontsize=9.3, color=INK)
    ax2.set_ylim(72, 103.5)
    ax2.grid(True, axis="y", color=GRID, linewidth=0.7)
    ax2.legend(loc="lower right", fontsize=7.5, frameon=True, facecolor="white", edgecolor=BORDER)

    plt.tight_layout(pad=1.45)
    fig.savefig(FIG_DIR / "table2_audit_and_referee.png", dpi=240)
    plt.close(fig)


def build_fig4_leakage_and_bisection() -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.45), dpi=240)
    fig.patch.set_facecolor("white")
    for ax in (ax1, ax2):
        despine(ax)

    # Panel a: Exact 2-Shot Sibling-Exemplar Leakage Curve across R = 1..8 Runs
    runs = list(range(1, 9))
    p_no_4fam = math.comb(16, 2) / math.comb(19, 2)  # 120 / 171
    p_no_2fam = math.comb(18, 2) / math.comb(19, 2)  # 153 / 171
    leak_4 = [(1.0 - (p_no_4fam ** r)) * 100.0 for r in runs]
    leak_2 = [(1.0 - (p_no_2fam ** r)) * 100.0 for r in runs]
    leak_lofo = [0.0 for _ in runs]

    ax1.plot(runs, leak_4, color=CRIMSON, linewidth=2.3, marker="o", markersize=5.2, label="4-variant families (Andrew*, ccitt509*)")
    ax1.plot(runs, leak_2, color=VIOLET, linewidth=2.1, linestyle="--", marker="s", markersize=4.8, label="2-variant family (NSPK / NSSK)")
    ax1.plot(runs, leak_lofo, color=EMERALD, linewidth=2.4, marker="^", markersize=5.0, label="Leave-one-family-out split (0.0% leak)")
    ax1.fill_between(runs, 0, leak_4, color="#FFE4E6", alpha=0.40)

    ax1.scatter([1, 5], [leak_4[0], leak_4[4]], color=CRIMSON, s=55, zorder=5)
    ax1.annotate(
        f"5 Grok runs: {leak_4[4]:.2f}% chance\na sibling ground-truth SPDL\nappeared as a 2-shot prompt\n(29.82% on single run)",
        xy=(5, leak_4[4]),
        xytext=(2.35, 48.0),
        fontsize=7.8,
        fontweight="bold",
        color=CRIMSON,
        bbox=dict(boxstyle="round,pad=0.28", facecolor="#FFF1F2", edgecolor="#FECDD3"),
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.1),
    )

    ax1.text(-0.11, 1.07, "a", transform=ax1.transAxes, fontsize=14, fontweight="bold", color=INK, va="top")
    ax1.set_title("2-shot sibling-family exemplar leakage (p. 12)", fontsize=10.3, fontweight="bold", pad=10, color=INK)
    ax1.set_xlabel("Independent evaluation runs R", fontsize=9.3, color=INK)
    ax1.set_ylabel("Cumulative sibling-leak probability (%)", fontsize=9.3, color=INK)
    ax1.set_xticks(runs)
    ax1.set_xlim(0.7, 8.3)
    ax1.set_ylim(-3, 103)
    ax1.grid(True, axis="y", color=GRID, linewidth=0.7)
    ax1.legend(loc="upper left", fontsize=7.7, frameon=True, facecolor="white", edgecolor=BORDER)

    # Panel b: Shapiro Divide-and-Query Bisection + Min-Cut Slicing vs Blind Full-Model Retries
    spec_lines = np.array([17, 28, 44, 120, 250, 512, 1024])
    # Full-model k=3 regeneration re-emits 3 * s lines; Shapiro Divide-and-Query isolates faulty step in ceil(log2(s)) oracle checks
    blind_lines_evaluated = 3 * spec_lines
    shapiro_queries = np.array([math.ceil(math.log2(int(s))) for s in spec_lines])

    ax2.set_yscale("log")
    ax2.plot(spec_lines, blind_lines_evaluated, color=CRIMSON, linewidth=2.2, linestyle="--", marker="o", markersize=5.0, label="Blind k = 3 full-model regeneration (lines re-sampled)")
    ax2.plot(spec_lines, spec_lines, color=AMBER, linewidth=1.8, linestyle=":", marker="^", markersize=4.6, label="Linear line-by-line manual audit")
    ax2.plot(spec_lines, shapiro_queries, color=NAVY, linewidth=2.4, marker="s", markersize=5.2, label=r"Shapiro Divide-and-Query bisection ($\lceil \log_2 s \rceil$ queries)")

    ax2.annotate(
        "ccitt509-1 (17 lines): <= 5 queries\nWooLam (44 lines): <= 6 queries\n1,024-line RFC slice: <= 10 queries",
        xy=(44, 6),
        xytext=(210, 12.5),
        fontsize=7.9,
        fontweight="bold",
        color=NAVY,
        bbox=dict(boxstyle="round,pad=0.28", facecolor="#EFF6FF", edgecolor="#BFDBFE"),
        arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.1),
    )

    ax2.text(-0.11, 1.07, "b", transform=ax2.transAxes, fontsize=14, fontweight="bold", color=INK, va="top")
    ax2.set_title("Fault localization scaling from SPORE to IETF RFCs", fontsize=10.3, fontweight="bold", pad=10, color=INK)
    ax2.set_xlabel("Protocol model / RFC crux size s (statements)", fontsize=9.3, color=INK)
    ax2.set_ylabel("Statements re-sampled / oracle queries (log)", fontsize=9.3, color=INK)
    ax2.set_xlim(0, 1070)
    ax2.set_ylim(2, 4500)
    ax2.grid(True, axis="y", color=GRID, linewidth=0.7)
    ax2.legend(loc="upper left", fontsize=7.6, frameon=True, facecolor="white", edgecolor=BORDER)

    plt.tight_layout(pad=1.45)
    fig.savefig(FIG_DIR / "sibling_leakage_and_bisection.png", dpi=240)
    plt.close(fig)


def build_gif1_dh_mitm_trap() -> None:
    """Animated 4-step Dolev-Yao trace proving why `const exp: Function;` falsely certifies broken DH as OK."""
    stages = [
        (0, "Step 1 / 4  |  Initiator Alice Sends Diffie-Hellman Share exp(g, a); Active MITM Injects exp(g, n_I)"),
        (1, "Step 2 / 4  |  Alice Computes Key exp(exp(g, n_I), a) and Encrypts {SecretDH}"),
        (2, "Step 3 / 4  |  Free SPDL Algebra (const exp: Function;) vs. True Abelian Diffie-Hellman"),
        (3, "Step 4 / 4  |  Bicameral Allow(S) Gate Blocks Unsound Free-Function Lowering Before Scyther"),
    ]
    frames: list[Image.Image] = []
    durations: list[int] = []

    for step_id, stitle in stages:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.45), dpi=135)
        fig.patch.set_facecolor("white")
        fig.suptitle(stitle, fontsize=10.8, fontweight="bold", color=INK, y=0.96)

        # Panel a: Scyther Free Term Algebra (`const exp: Function;`, Peng et al. p. 16)
        ax1.set_facecolor("#FFF1F2" if step_id >= 2 else LIGHT_BG)
        for sp in ax1.spines.values():
            sp.set_edgecolor(CRIMSON if step_id >= 2 else BORDER)
            sp.set_linewidth(1.2 if step_id >= 2 else 0.9)
        ax1.set_xticks([])
        ax1.set_yticks([])
        ax1.set_xlim(0, 1)
        ax1.set_ylim(0, 1)
        ax1.set_title("a  Uninterpreted SPDL (`const exp: Function;`, p. 16)", fontsize=9.3, fontweight="bold", color=CRIMSON, pad=7)

        draw_box(ax1, 0.035, 0.72, 0.235, 0.185, "Alice (Role A)", "fresh a: Nonce;\nSecretDH", "#FFFFFF", NAVY, t_col=NAVY)
        draw_box(ax1, 0.40, 0.72, 0.235, 0.185, "Dolev-Yao MITM", "Knows g, n_I\nIntercepts wire", "#FFE4E6", CRIMSON, t_col=CRIMSON)
        draw_box(ax1, 0.725, 0.72, 0.24, 0.185, "Scyther Engine", "Free term algebra\nNo DH equations", "#FFFFFF", SLATE, t_col=INK)

        if step_id >= 0:
            draw_arrow(ax1, 0.278, 0.84, 0.392, 0.84, NAVY)
            ax1.text(0.335, 0.925, "exp(g, a)", ha="center", fontsize=6.8, fontweight="bold", color=NAVY)
            draw_arrow(ax1, 0.392, 0.775, 0.278, 0.775, CRIMSON)
            ax1.text(0.335, 0.678, "exp(g, n_I)", ha="center", fontsize=6.8, fontweight="bold", color=CRIMSON)

        if step_id >= 1:
            c_box = FancyBboxPatch((0.04, 0.43), 0.92, 0.20, boxstyle="round,pad=0.008,rounding_size=0.02", facecolor="white", edgecolor=BORDER, linewidth=1.0)
            ax1.add_patch(c_box)
            ax1.text(0.50, 0.56, "Wire Ciphertext:  { SecretDH }_exp(exp(g, n_I), a)", ha="center", va="center", fontsize=8.0, fontweight="bold", color=INK)
            ax1.text(0.50, 0.475, "Intruder synthesizes candidate key:  exp(exp(g, a), n_I)", ha="center", va="center", fontsize=7.5, color=SLATE)

        if step_id >= 2:
            v_box = FancyBboxPatch((0.04, 0.08), 0.92, 0.28, boxstyle="round,pad=0.008,rounding_size=0.02", facecolor="#FFE4E6", edgecolor=CRIMSON, linewidth=1.4)
            ax1.add_patch(v_box)
            ax1.text(0.50, 0.27, "Free-Algebra Term Check:  exp(exp(g, a), n_I)  !=  exp(exp(g, n_I), a)", ha="center", va="center", fontsize=7.8, fontweight="bold", color=CRIMSON)
            ax1.text(0.50, 0.155, "Scyther Verdict:  Secret(SecretDH) = OK [Verified]  (FALSE PROOF!)", ha="center", va="center", fontsize=7.6, fontweight="bold", color="#881337")

        # Panel b: True Abelian Diffie-Hellman + Bicameral Allow(S) Gate
        ax2.set_facecolor("#ECFDF5" if step_id >= 2 else LIGHT_BG)
        for sp in ax2.spines.values():
            sp.set_edgecolor(EMERALD if step_id >= 2 else BORDER)
            sp.set_linewidth(1.2 if step_id >= 2 else 0.9)
        ax2.set_xticks([])
        ax2.set_yticks([])
        ax2.set_xlim(0, 1)
        ax2.set_ylim(0, 1)
        ax2.set_title("b  Abelian DH Algebra & Bicameral Allow(S) Gate (This study)", fontsize=9.3, fontweight="bold", color=EMERALD, pad=7)

        draw_box(ax2, 0.05, 0.72, 0.27, 0.19, "Structured PDL", "Primitive: DH exp\nUnauthenticated", "#FFFFFF", NAVY, t_col=NAVY)
        draw_box(ax2, 0.37, 0.72, 0.27, 0.19, "Bicameral Allow(S)", "Vetoes free `const exp`\nbefore SPDL rewrite", "#ECFDF5", EMERALD, t_col=EMERALD)
        draw_box(ax2, 0.69, 0.72, 0.26, 0.19, "Equational Prover", "Tamarin / ProVerif\n(g^x)^y = (g^y)^x", "#EFF6FF", NAVY, t_col=NAVY)
        draw_arrow(ax2, 0.325, 0.815, 0.365, 0.815, EMERALD)
        draw_arrow(ax2, 0.645, 0.815, 0.685, 0.815, NAVY)

        if step_id >= 1:
            e_box = FancyBboxPatch((0.06, 0.43), 0.88, 0.20, boxstyle="round,pad=0.01,rounding_size=0.02", facecolor="white", edgecolor=BORDER, linewidth=1.0)
            ax2.add_patch(e_box)
            ax2.text(0.50, 0.56, r"Abelian Unification:  $(g^{n_I})^a  =_{\mathcal{E}_{\mathrm{DH}}}  (g^a)^{n_I}$", ha="center", va="center", fontsize=8.4, fontweight="bold", color=NAVY)
            ax2.text(0.50, 0.475, "Active MITM intruder derives exact encryption key & recovers SecretDH!", ha="center", va="center", fontsize=7.6, color=CRIMSON, fontweight="bold")

        if step_id == 2:
            g_box = FancyBboxPatch((0.06, 0.08), 0.88, 0.28, boxstyle="round,pad=0.01,rounding_size=0.02", facecolor="#D1FAE5", edgecolor=EMERALD, linewidth=1.4)
            ax2.add_patch(g_box)
            ax2.text(0.50, 0.265, "True Security Verdict:  SecretDH = FAIL [Active MITM Attack Detected]", ha="center", va="center", fontsize=8.0, fontweight="bold", color=EMERALD)
            ax2.text(0.50, 0.155, "Zero false-OK security certifications on Diffie-Hellman, XOR, or Pairings", ha="center", va="center", fontsize=7.7, color=INK)
        elif step_id == 3:
            g_box = FancyBboxPatch((0.06, 0.08), 0.88, 0.28, boxstyle="round,pad=0.01,rounding_size=0.02", facecolor="#D1FAE5", edgecolor=EMERALD, linewidth=1.4)
            ax2.add_patch(g_box)
            ax2.text(0.50, 0.27, "Galois Trace-Inclusion Invariant Preserved Across All 3 Traps:", ha="center", va="center", fontsize=8.0, fontweight="bold", color=EMERALD)
            ax2.text(0.50, 0.155, r"$\mathrm{Traces}_{\mathrm{DY}}(\mathcal{N}) \subseteq \gamma(\mathcal{M}_{\mathrm{SPDL}})$  |  Defaults (ii)/(iii) + Free-Exp Blocked", ha="center", va="center", fontsize=7.8, fontweight="bold", color=INK)

        plt.tight_layout(rect=[0, 0, 1, 0.93])
        frames.append(fig_to_pil(fig, dpi=135))
        durations.append(1800)

    save_optimized_gif(
        frames,
        durations,
        FIG_DIR / "dolev_yao_dh_mitm_trap.gif",
        SCRATCH_DIR / "scyther_gif1_keyframe.png",
        key_idx=2,
    )


def build_gif2_grammar_and_claim_auditor() -> None:
    """Animated 4-stage repair pipeline walking an AndrewRpc specification through all 4 verification gates."""
    stages = [
        (0, r"Stage 1 / 4  |  Pre-Compilation Distribution Gate ($A_{\tau^\ast}$ & Top-16 Pigeonhole Exactness)"),
        (1, r"Stage 2 / 4  |  Kinded $\mathrm{KeyTerm}^\star$ & Def-Use Role Projection (Repairs Definitions 1-3)"),
        (2, r"Stage 3 / 4  |  Reverse Counterfactual Claim Auditor (Catches Omitted AndrewRpc Claims)"),
        (3, r"Stage 4 / 4  |  4-Family Kloster-Jensen Brier Referee ($99.12\%$ Mean, $+19.0\ \mathrm{pp}$ Floor)"),
    ]
    frames: list[Image.Image] = []
    durations: list[int] = []

    gate_cards = [
        ("1. Ambiguity Gate", r"$A_{\tau^\ast}(\mathbf{p}) \geq 2 \rightarrow$ conservative" + "\n" + r"$Z=0$ `var` fallback (no Default ii/iii)"),
        ("2. Kinded SPDL Rewriter", r"Admits `{succ(Na), Nb}Kab` (`SessionKey`)" + "\nProjects `fresh Na` (A) -> `var Na` (B)"),
        ("3. Claim Coverage Audit", "Ablates goal clauses in N:\nflags missing `Nisynch_A2` & `Niagree_A3`"),
        ("4. Cross-Family Referee", "Pools Grok + DeepSeek + GPT + GLM:\nraises min floor 75.6% -> 94.6%"),
    ]

    for step_id, stitle in stages:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.45), dpi=135)
        fig.patch.set_facecolor("white")
        fig.suptitle(stitle, fontsize=10.8, fontweight="bold", color=INK, y=0.96)

        # Left: 4 sequential pipeline gates lighting up
        ax1.set_facecolor(LIGHT_BG)
        for sp in ax1.spines.values():
            sp.set_edgecolor(BORDER)
        ax1.set_xticks([])
        ax1.set_yticks([])
        ax1.set_xlim(0, 1)
        ax1.set_ylim(0, 1)
        ax1.set_title("a  Four-gate stochastic-to-formal verification firewall", fontsize=9.3, fontweight="bold", color=NAVY, pad=7)

        for idx, (g_title, g_sub) in enumerate(gate_cards):
            y_top = 0.76 - idx * 0.23
            is_curr = idx == step_id
            is_done = idx < step_id
            fc = "#ECFDF5" if is_curr else ("#EFF6FF" if is_done else "#FFFFFF")
            ec = EMERALD if is_curr else (NAVY if is_done else BORDER)
            badge = "ACTIVE" if is_curr else ("PASSED" if is_done else "PENDING")
            b_col = EMERALD if is_curr else (NAVY if is_done else SLATE)
            patch = FancyBboxPatch((0.05, y_top), 0.90, 0.18, boxstyle="round,pad=0.006,rounding_size=0.02", facecolor=fc, edgecolor=ec, linewidth=1.5 if is_curr else 1.0)
            ax1.add_patch(patch)
            ax1.text(0.08, y_top + 0.13, g_title, va="center", fontsize=8.3, fontweight="bold", color=b_col)
            ax1.text(0.92, y_top + 0.13, badge, ha="right", va="center", fontsize=7.4, fontweight="bold", color=b_col)
            ax1.text(0.08, y_top + 0.055, g_sub.replace("\n", "  |  "), va="center", fontsize=7.1, color=INK if (is_curr or is_done) else SLATE)

        # Right: Live concrete protocol inspection state on AndrewRpc
        ax2.set_facecolor(LIGHT_BG)
        for sp in ax2.spines.values():
            sp.set_edgecolor(BORDER)
        ax2.set_xticks([])
        ax2.set_yticks([])
        ax2.set_xlim(0, 1)
        ax2.set_ylim(0, 1)
        ax2.set_title("b  Live diagnostic trace on Andrew Secure RPC", fontsize=9.3, fontweight="bold", color=EMERALD, pad=7)

        code_panels = [
            [
                "Input clause: 'A and B exchange session key Kab...'",
                "Top-16 API logprobs: K = 16, pigeonhole cap 1/17 = 0.0588",
                "Decision watermark: tau* = c_o / (R_c + C_m) = 0.060",
                "Forecast split: P(fresh Kab) = 0.52, P(var Kab) = 0.44",
                "A_0.06(p) = 2 >= 2  ->  VETO silent Default (iii)!",
                "Action: Project Kab as received `var Kab: SessionKey;`",
            ],
            [
                "Peng Eq. (18): KeyTerm ::= pk(t) | sk(t) | k(t1, t2)",
                "  Step 2 `{succ(Na), Nb}Kab`  ->  SYNTAX REJECTED (False)",
                "Repaired Kinded KeyTerm*: Sigma(Kab) = SessionKey in T_key",
                "  Step 2 `{succ(Na), Nb}Kab`  ->  WELL-TYPED (True)",
                "  Invalid `{Nb}Na` (Nonce)    ->  REJECTED (True)",
                "Def-Use: role A `fresh Na` -> role B `var Na` + recv_2(B,A,m)",
            ],
            [
                "Candidate SPDL: 8 send/recv events + only `Secret_A1`",
                "  Peng EM precision = 9 / 9 = 100.0%  (Scyther = OK!)",
                "Reverse Counterfactual Ablation across Security Goals:",
                "  d_1 ('key secrecy')         -> |Delta V| = 0.62 (COVERED)",
                "  d_2 ('message synch')       -> |Delta V| = 0.00 (MISSING!)",
                "  d_3 ('non-injective agree') -> |Delta V| = 0.00 (MISSING!)",
                "Restored 6/6 claims -> Scyther catches both real attacks!",
            ],
            [
                "Cross-Architecture Disagreement Check (20-Protocol Suite):",
                "  Grok-4 Fast mean:       98.23%  (floor 92.9%)",
                "  DeepSeek-V3.2-Exp mean: 93.30%  (floor 75.6% < Mao 93.57%)",
                "  GPT-5.1-Codex mean:     94.22%  (floor 84.6% < Mao 94.32%)",
                "  GLM-4.6 mean:           96.31%  (floor 89.5%)",
                "4-Family Referee (D_4 > 0): 99.12% mean | 94.6% floor (+19 pp)",
            ],
        ]
        cbox = FancyBboxPatch((0.04, 0.07), 0.92, 0.84, boxstyle="round,pad=0.01,rounding_size=0.02", facecolor="#0F172A", edgecolor=NAVY, linewidth=1.3)
        ax2.add_patch(cbox)
        lines = code_panels[step_id]
        for l_idx, ln in enumerate(lines):
            y_ln = 0.82 - l_idx * 0.115
            col = "#6EE7B7" if ("WELL-TYPED" in ln or "COVERED" in ln or "4-Family" in ln or "Restored" in ln or "Action:" in ln) else ("#FDA4AF" if ("REJECTED (False)" in ln or "MISSING" in ln or "100.0%" in ln or "< Mao" in ln) else "#E2E8F0")
            ax2.text(0.075, y_ln, ln, va="center", fontsize=7.55, family="monospace", fontweight="bold" if col != "#E2E8F0" else "normal", color=col)

        plt.tight_layout(rect=[0, 0, 1, 0.93])
        frames.append(fig_to_pil(fig, dpi=135))
        durations.append(1850)

    save_optimized_gif(
        frames,
        durations,
        FIG_DIR / "grammar_and_claim_auditor.gif",
        SCRATCH_DIR / "scyther_gif2_keyframe.png",
        key_idx=2,
    )


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    build_fig1_pipeline_schematic()
    build_fig2_grammar_and_claim_paradox()
    build_fig3_table2_audit()
    build_fig4_leakage_and_bisection()
    build_gif1_dh_mitm_trap()
    build_gif2_grammar_and_claim_auditor()
    print("[PASS] Generated all 6 visuals in", FIG_DIR)


if __name__ == "__main__":
    main()
