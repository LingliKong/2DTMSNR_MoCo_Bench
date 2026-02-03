"""
Visualization functions for detection comparison.
"""
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

from .config import FIGSIZE_SUB, LABEL_COLOR_MAP


def set_publication_style():
    """Set Matplotlib rcParams for publication-quality figures."""
    plt.rcParams.update({
        "figure.dpi": 300,
        "savefig.dpi": 300,
        "figure.figsize": (3.35, 2.5),
        "font.size": 9,
        "font.family": "DejaVu Sans",
        "axes.titlesize": 10,
        "axes.labelsize": 9,
        "axes.linewidth": 0.8,
        "axes.grid": True,
        "grid.color": "#cccccc",
        "grid.linestyle": "-",
        "grid.linewidth": 0.5,
        "grid.alpha": 0.6,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "xtick.direction": "out",
        "ytick.direction": "out",
        "legend.fontsize": 7,
        "legend.frameon": False,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    })


def make_lightdark_cmap(base_color, light=0.6, dark=0.6, name="lightdark"):
    """
    Build a colormap centered on base_color.
    
    Args:
        base_color: Base color for the colormap
        light: Mix factor with white (0..1)
        dark: Mix factor with black (0..1)
        name: Name for the colormap
    
    Returns:
        LinearSegmentedColormap
    """
    base  = np.array(mcolors.to_rgb(base_color))
    white = np.array((1, 1, 1))
    black = np.array((0, 0, 0))
    light_c = (1 - light) * base + light * white
    dark_c  = (1 - dark)  * base + dark  * black
    return mcolors.LinearSegmentedColormap.from_list(name, [light_c, base, dark_c])


def plot_combined_ranked_score_diff(all_m_sorted, all_labels, all_pct_pos, 
                                    save_path=None, show=True, title=None):
    """
    Plot all ranked score differences overlaid in one figure.
    
    Args:
        all_m_sorted: List of sorted match dataframes
        all_labels: List of (baseline, comparison) label tuples
        all_pct_pos: List of positive percentages (pre-calculated)
        save_path: Path to save the figure
        show: Whether to display the figure
        title: Optional title for the plot
    """
    fig, ax = plt.subplots()
    fig.set_size_inches(*FIGSIZE_SUB)

    # Build color map per label
    label_list = []
    for lb in all_labels:
        label_list.extend(list(lb))
    label_colors = {label: LABEL_COLOR_MAP[label] for label in label_list}

    # Global min/max for consistent normalization
    all_diffs = []
    for m_sorted in all_m_sorted:
        all_diffs.extend(m_sorted["score_diff"].values)
    if len(all_diffs) == 0:
        return
    vmin = np.min(all_diffs)
    vmax = np.max(all_diffs)

    # Plot each comparison
    handles = []
    seen = set()
    for i, (m_sorted, labels_pair) in enumerate(zip(all_m_sorted, all_labels)):
        base_label, cmp_label = labels_pair
        color = label_colors.get(cmp_label)
        x_vals = np.arange(len(m_sorted)) / max(1, len(m_sorted))
        cmap = make_lightdark_cmap(color, light=0.5, dark=0.6)
        norm = mcolors.Normalize(vmin=vmin, vmax=vmax)
        ax.scatter(x_vals, m_sorted["score_diff"], s=8, c=m_sorted["score_diff"], 
                  cmap=cmap, norm=norm, alpha=0.7, edgecolors="none")

        # Vertical line at value closest to 0
        scores = m_sorted["score_diff"].to_numpy()
        if len(scores) > 0 and np.isfinite(scores).any():
            idx_closest = int(np.nanargmin(np.abs(scores)))
            ax.axvline(idx_closest/len(m_sorted), color=color, linestyle="dotted", linewidth=0.8)

        # Use pre-calculated percentage for legend
        pct_pos = all_pct_pos[i]
        if cmp_label not in seen:
            handles.append(Line2D([0], [0], color=color, linewidth=2, 
                                 label=f"SNR$_{{{base_label}}}$ - SNR$_{{{cmp_label}}}$ ({pct_pos:.1f}%)"))
            seen.add(cmp_label)
    
    ax.axhline(0.0, color="#666666", linestyle="--", linewidth=0.8)
    ax.set_xlabel("Detections sorted by SNR difference")
    ax.set_ylabel("SNR difference")
    ax.set_xlim(-0.05, 1.05)
    ax.set_xticks([])
    if handles:
        ax.legend(handles=handles, frameon=False, fancybox=False, loc="lower left", 
                  fontsize=6.5, handlelength=1.5, handletextpad=0.5)

    if title is not None:
        ax.set_title(title)
    fig.tight_layout()
    if save_path:
        fig.savefig(save_path, bbox_inches="tight")
    if show:
        plt.show()
    plt.close(fig)


def plot_combined_score_hist(all_scores, all_labels, save_path=None, show=True, 
                             title=None, mode="fill_outline", fill_alpha=0.35):
    """
    Plot all score histograms overlaid in one figure.
    
    Args:
        all_scores: List of (baseline_scores, comparison_scores) tuples
        all_labels: List of (baseline, comparison) label tuples
        save_path: Path to save the figure
        show: Whether to display the figure
        title: Optional title for the plot
        mode: Histogram mode ('outline', 'fill', 'fill_outline')
        fill_alpha: Alpha value for filled histograms
    """
    fig, ax = plt.subplots()
    fig.set_size_inches(*FIGSIZE_SUB)

    # Collect unique datasets and assign colors
    unique_scores = {}
    labels_order = []
    for scores_pair, labels_pair in zip(all_scores, all_labels):
        s1, s2 = scores_pair
        lb1, lb2 = labels_pair
        if lb1 not in unique_scores:
            unique_scores[lb1] = s1
            labels_order.append(lb1)
        if lb2 not in unique_scores:
            unique_scores[lb2] = s2
            labels_order.append(lb2)
    label_colors = {label: LABEL_COLOR_MAP[label] for label in labels_order}

    if len(unique_scores) == 0:
        return

    # Common bins across all datasets
    all_vals = np.concatenate([s.values for s in unique_scores.values()])
    bins = np.histogram_bin_edges(all_vals, bins=30)

    handles = []
    for lab in labels_order:
        s = unique_scores[lab]
        c = label_colors[lab]
        if mode == "outline":
            ax.hist(s, bins=bins, histtype='step', color=c, linewidth=1.2, label=lab)
            handles.append(Patch(facecolor=mcolors.to_rgba(c, 0.0), edgecolor=c, linewidth=1.2, label=lab))
        elif mode == "fill":
            ax.hist(s, bins=bins, color=c, alpha=fill_alpha, label=lab, edgecolor="none")
            handles.append(Patch(facecolor=mcolors.to_rgba(c, fill_alpha), edgecolor=c, linewidth=1.2, label=lab))
        else:  # fill_outline
            ax.hist(s, bins=bins, color=c, alpha=fill_alpha, label=lab, edgecolor="none")
            ax.hist(s, bins=bins, histtype='step', color=c, linewidth=1.2, label="_nolegend_")
            handles.append(Patch(facecolor=mcolors.to_rgba(c, fill_alpha), edgecolor=c, linewidth=1.2, label=lab))

    ax.set_xlabel("2DTM SNR")
    ax.set_ylabel("Number of detections")
    if handles:
        ax.legend(handles=handles, frameon=False, fancybox=False)

    if title is not None:
        ax.set_title(title)
    fig.tight_layout()
    if save_path:
        fig.savefig(save_path, bbox_inches="tight")
    if show:
        plt.show()
    plt.close(fig)


def plot_combined_counts_boxplot(all_counts, all_labels, save_path=None, show=True, title=None):
    """
    Plot all count boxplots in one figure.
    
    Args:
        all_counts: List of (baseline_counts, comparison_counts) tuples
        all_labels: List of (baseline, comparison) label tuples
        save_path: Path to save the figure
        show: Whether to display the figure
        title: Optional title for the plot
    """
    fig, ax = plt.subplots()
    fig.set_size_inches(3.0, 2.6)

    # Collect unique datasets and assign colors
    unique_counts = {}
    labels_order = []
    for counts_pair, labels_pair in zip(all_counts, all_labels):
        c1, c2 = counts_pair
        lb1, lb2 = labels_pair
        if lb1 not in unique_counts:
            unique_counts[lb1] = c1
            labels_order.append(lb1)
        if lb2 not in unique_counts:
            unique_counts[lb2] = c2
            labels_order.append(lb2)
    label_colors = {label: LABEL_COLOR_MAP[label] for label in labels_order}

    if len(unique_counts) == 0:
        return

    # Boxplot for all datasets
    count_arrays = [unique_counts[lab].values for lab in labels_order]
    box = ax.boxplot(
        count_arrays,
        tick_labels=labels_order,
        patch_artist=True,
        showmeans=True,
        meanprops={"marker": "o", "markerfacecolor": "white", "markeredgecolor": "#333333", "markersize": 3.5},
        boxprops={"linewidth": 0.8},
        whiskerprops={"linewidth": 0.8},
        capprops={"linewidth": 0.8},
        medianprops={"color": "#333333", "linewidth": 1.0}
    )

    for patch, lab in zip(box['boxes'], labels_order):
        patch.set_facecolor(label_colors[lab])
        patch.set_alpha(0.35)

    ax.set_xticklabels(labels_order, rotation=30, ha='center')
    ax.set_ylabel("2DTM detections per image")
    if title is not None:
        ax.set_title(title)
    fig.tight_layout()
    if save_path:
        fig.savefig(save_path, bbox_inches="tight")
    if show:
        plt.show()
    plt.close(fig)
