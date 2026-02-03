"""
Data processing functions for detection comparison.
"""
import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist
from scipy.optimize import linear_sum_assignment

from .utils import safe_basename, count_per_file


def match_detections(df1, df2, radius=10.0, use_basename=True):
    """
    One-to-one matching of points for the same filename within a radius.
    
    Args:
        df1: First dataframe with detection coordinates
        df2: Second dataframe with detection coordinates
        radius: Maximum distance for matching (default: 10.0)
        use_basename: Use basename for file matching (default: True)
    
    Returns:
        matches_df: DataFrame with matched detections
        summary: Per-file summary statistics
    """
    a = df1.copy()
    b = df2.copy()
    a["__key__"] = a["cisTEMOriginalImageFilename"].map(safe_basename) if use_basename else a["cisTEMOriginalImageFilename"]
    b["__key__"] = b["cisTEMOriginalImageFilename"].map(safe_basename) if use_basename else b["cisTEMOriginalImageFilename"]

    matches = []
    for key in sorted(set(a["__key__"]).intersection(b["__key__"])):
        A = a[a["__key__"] == key].reset_index(drop=False)
        B = b[b["__key__"] == key].reset_index(drop=False)

        if A.empty or B.empty:
            continue

        # Distance matrix between all points in A and B
        D = cdist(
            A[["cisTEMOriginalXPosition","cisTEMOriginalYPosition"]].to_numpy(),
            B[["cisTEMOriginalXPosition","cisTEMOriginalYPosition"]].to_numpy(),
            metric="euclidean"
        )

        # Hungarian assignment with radius constraint
        big = 1e9
        pad_n = max(D.shape)
        D_pad = np.full((pad_n, pad_n), big, dtype=float)
        D_pad[:D.shape[0], :D.shape[1]] = D
        row_ind, col_ind = linear_sum_assignment(D_pad)
        valid = (row_ind < D.shape[0]) & (col_ind < D.shape[1]) & (D_pad[row_ind, col_ind] <= radius)

        for r, c in zip(row_ind[valid], col_ind[valid]):
            d = D[r, c]
            matches.append({
                "cisTEMOriginalImageFilename": A.loc[r, "cisTEMOriginalImageFilename"],
                "basename": key,
                "idx_df1": A.loc[r, "index"],
                "x1": A.loc[r, "cisTEMOriginalXPosition"],
                "y1": A.loc[r, "cisTEMOriginalYPosition"],
                "score1": A.loc[r, "cisTEMScore"],
                "idx_df2": B.loc[c, "index"],
                "x2": B.loc[c, "cisTEMOriginalXPosition"],
                "y2": B.loc[c, "cisTEMOriginalYPosition"],
                "score2": B.loc[c, "cisTEMScore"],
                "distance": d
            })

    # Build dataframe with stable columns
    expected_cols = [
        "cisTEMOriginalImageFilename", "basename", "idx_df1",
        "x1", "y1", "score1", "idx_df2", "x2", "y2", "score2", "distance"
    ]
    matches_df = pd.DataFrame(matches, columns=expected_cols)
    
    if not matches_df.empty:
        matches_df = matches_df.sort_values(["basename", "distance"]).reset_index(drop=True)
        summary = (
            matches_df.groupby("basename")
            .agg(
                n_matches=("basename", "size"),
                mean_dist=("distance", "mean"),
                max_dist=("distance", "max"),
                min_dist=("distance", "min")
            )
            .reset_index()
            .sort_values("n_matches", ascending=False)
        )
    else:
        print("No matches found")
        summary = pd.DataFrame({
            "basename": pd.Series(dtype=str),
            "n_matches": pd.Series(dtype=int),
            "mean_dist": pd.Series(dtype=float),
            "max_dist": pd.Series(dtype=float),
            "min_dist": pd.Series(dtype=float),
        })

    return matches_df, summary


def calculate_statistics(m_sorted, df_base, df_cmp, label_base, label_cmp):
    """
    Calculate statistics for a comparison pair.
    
    Args:
        m_sorted: Sorted matches dataframe
        df_base: Baseline dataframe
        df_cmp: Comparison dataframe
        label_base: Baseline label
        label_cmp: Comparison label
    
    Returns:
        Dictionary with statistics
    """
    scores = m_sorted["score_diff"].to_numpy()
    pct_pos = float(np.sum(scores > 0)) / float(len(scores)) * 100.0 if len(scores) > 0 else 0.0
    pct_neg = float(np.sum(scores < 0)) / float(len(scores)) * 100.0 if len(scores) > 0 else 0.0
    pct_eql = 100 - pct_pos - pct_neg

    counts1 = count_per_file(df_base, "cisTEMOriginalImageFilename")
    counts2 = count_per_file(df_cmp, "cisTEMOriginalImageFilename")
    scores1 = df_base["cisTEMScore"].dropna()
    scores2 = df_cmp["cisTEMScore"].dropna()

    return {
        'common_detections': len(m_sorted),
        'pct_pos': pct_pos,
        'pct_neg': pct_neg,
        'pct_eql': pct_eql,
        'counts1': counts1,
        'counts2': counts2,
        'scores1': scores1,
        'scores2': scores2
    }


def save_statistics_to_csv(all_scores, all_counts, all_common_detections, 
                           all_pct_pos, all_pct_neg, all_pct_eql, labels, csv_path):
    """
    Save statistics to CSV file.
    
    Args:
        all_scores: List of (baseline_scores, comparison_scores) tuples
        all_counts: List of (baseline_counts, comparison_counts) tuples
        all_common_detections: List of common detection counts
        all_pct_pos: List of positive percentages
        all_pct_neg: List of negative percentages
        labels: List of method labels
        csv_path: Path to save CSV file
    """
    stats_data = []
    
    # First row: baseline method
    scores_base, _ = all_scores[0]
    counts_base, _ = all_counts[0]
    
    stats_data.append({
        'Method': labels[0],
        'Commonly_detected_particles': '',
        'Baseline_better_pct': '',
        'Comparison_better_pct': '',
        'Base_Comp_same_pct': '',
        'SNR_mean': scores_base.mean(),
        'SNR_std': scores_base.std(),
        'SNR_median': scores_base.median(),
        'Detection_mean': counts_base.mean(),
        'Detection_std': counts_base.std(),
        'Detection_median': counts_base.median(),
        'Detection_total': counts_base.sum()
    })
    
    # Following rows: comparison methods
    for i in range(1, len(labels)):
        _, scores_cmp = all_scores[i-1]
        _, counts_cmp = all_counts[i-1]
        
        stats_data.append({
            'Method': labels[i],
            'Commonly_detected_particles': all_common_detections[i-1],
            'Baseline_better_pct': all_pct_pos[i-1],
            'Comparison_better_pct': all_pct_neg[i-1],
            'Base_Comp_same_pct': all_pct_eql[i-1],
            'SNR_mean': scores_cmp.mean(),
            'SNR_std': scores_cmp.std(),
            'SNR_median': scores_cmp.median(),
            'Detection_mean': counts_cmp.mean(),
            'Detection_std': counts_cmp.std(),
            'Detection_median': counts_cmp.median(),
            'Detection_total': counts_cmp.sum()
        })
    
    stats_df = pd.DataFrame(stats_data)
    stats_df.to_csv(csv_path, index=False)
    print(f"Statistics saved to {csv_path}")
