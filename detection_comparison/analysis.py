"""
Main analysis workflow for detection comparison.
"""
import os
import starfile

from .utils import ensure_dir, safe_basename
from .data_processing import match_detections, calculate_statistics, save_statistics_to_csv
from .visualization import (
    set_publication_style,
    plot_combined_ranked_score_diff,
    plot_combined_score_hist,
    plot_combined_counts_boxplot
)


def run_analysis(config, results_output=None):
    """
    Run the complete analysis workflow.
    
    Args:
        config: Configuration dictionary with all parameters
        results_output: Optional list to collect output messages
    
    Returns:
        Dictionary with analysis results
    """
    if results_output is None:
        results_output = []
    
    def save_print(message):
        """Helper function to both print and save to results list."""
        print(message)
        results_output.append(str(message))
    
    # Extract configuration
    dataset_name = config['dataset_name']
    dim_y = config['dim_y']
    df_paths = config['methods']
    labels = config['labels']
    output_dir = config['output_dir']
    radius = config['radius']
    
    # Initialize output
    ensure_dir(output_dir)
    results_file = os.path.join(output_dir, "analysis_results.txt")
    
    # Apply publication style
    set_publication_style()
    
    save_print(f"-===============  ===============  {dataset_name} ===============  ===============-")
    
    # Read all dataframes
    dfs = [starfile.read(p) for p in df_paths]
    for idx, df in enumerate(dfs):
        save_print(f"{labels[idx]} head:")
        save_print(df.head().to_string())

    base = os.path.join(output_dir, f"{dataset_name}")

    # Baseline is the first dataframe
    df_base = dfs[0]
    label_base = labels[0]

    # Collect data for combined plots
    all_m_sorted = []
    all_labels = []
    all_scores = []
    all_counts = []
    all_common_detections = []
    all_pct_pos = []
    all_pct_neg = []
    all_pct_eql = []

    # Iterate over each comparison dataframe
    for i in range(1, len(dfs)):
        df_cmp = dfs[i]
        label_cmp = labels[i]
        
        save_print(5*"=============== ")
        save_print(f"current comparison method: {label_cmp}")

        # Special handling for CryoSPARC coordinate system
        if label_cmp == "CryoSPARC":
            df_cmp["cisTEMOriginalYPosition"] = dim_y - df_cmp["cisTEMOriginalYPosition"].to_numpy()
            save_print("CryoSPARC y coordinate flipped head")
            save_print(df_cmp.head().to_string())
            save_print(df_cmp["cisTEMOriginalImageFilename"].map(safe_basename).head().to_string())
            
        # Match detections between baseline and comparison method
        matches, per_file = match_detections(df_base, df_cmp, radius=radius, use_basename=True)

        # Process matches and calculate score differences
        m = matches.copy()
        m = m.dropna(subset=["score1", "score2"]).copy()
        m["score_diff"] = m["score1"] - m["score2"]
        
        save_print(f"commonly detected particle number: {len(m)}")
        m_sorted = m.sort_values("score_diff", ascending=False).reset_index(drop=True)

        # Calculate statistics
        stats = calculate_statistics(m_sorted, df_base, df_cmp, label_base, label_cmp)

        # Collect data for combined plots
        all_m_sorted.append(m_sorted)
        all_labels.append((label_base, label_cmp))
        all_scores.append((stats['scores1'], stats['scores2']))
        all_counts.append((stats['counts1'], stats['counts2']))
        all_common_detections.append(stats['common_detections'])
        all_pct_pos.append(stats['pct_pos'])
        all_pct_neg.append(stats['pct_neg'])
        all_pct_eql.append(stats['pct_eql'])

        # Print percentage statistics
        save_print(f"Method pairs: {label_base} vs {label_cmp}")
        save_print(f"Baseline better (positive): {stats['pct_pos']:.1f}%")
        save_print(f"Comparison better (negative): {stats['pct_neg']:.1f}%")
        save_print(f"Baseline & Comparison same (zero): {stats['pct_eql']:.1f}%")

        # Print statistics
        save_print("SNR records =======")
        save_print(f"mean of {label_base}: {stats['scores1'].mean()}")
        save_print(f"mean of {label_cmp}: {stats['scores2'].mean()}")
        save_print(f"std of {label_base}: {stats['scores1'].std()}")
        save_print(f"std of {label_cmp}: {stats['scores2'].std()}")
        save_print(f"median of {label_base}: {stats['scores1'].median()}")
        save_print(f"median of {label_cmp}: {stats['scores2'].median()}")

        save_print("detection records ========")
        save_print(f"mean of {label_base}: {stats['counts1'].mean()}")
        save_print(f"mean of {label_cmp}: {stats['counts2'].mean()}")
        save_print(f"std of {label_base}: {stats['counts1'].std()}")
        save_print(f"std of {label_cmp}: {stats['counts2'].std()}")
        save_print(f"median of {label_base}: {stats['counts1'].median()}")
        save_print(f"median of {label_cmp}: {stats['counts2'].median()}")
        save_print(f"total of {label_base}: {stats['counts1'].sum()}")
        save_print(f"total of {label_cmp}: {stats['counts2'].sum()}")

    # Save statistics to CSV
    csv_path = base + "_statistics.csv"
    save_statistics_to_csv(all_scores, all_counts, all_common_detections, 
                          all_pct_pos, all_pct_neg, all_pct_eql, labels, csv_path)

    # Generate combined plots
    plot_combined_ranked_score_diff(all_m_sorted, all_labels, all_pct_pos,
                                   save_path=base + "_combined_ranked_diff.pdf", show=False)
    plot_combined_ranked_score_diff(all_m_sorted, all_labels, all_pct_pos,
                                   save_path=base + "_combined_ranked_diff.png", show=False)

    plot_combined_score_hist(all_scores, all_labels, 
                           save_path=base + "_combined_hist.pdf", show=False, 
                           mode="fill_outline", fill_alpha=0.35)
    plot_combined_score_hist(all_scores, all_labels, 
                           save_path=base + "_combined_hist.png", show=False, 
                           mode="fill_outline", fill_alpha=0.35)

    plot_combined_counts_boxplot(all_counts, all_labels, 
                               save_path=base + "_combined_box_counts.pdf", show=False)
    plot_combined_counts_boxplot(all_counts, all_labels, 
                               save_path=base + "_combined_box_counts.png", show=False)

    # Save all collected results to text file
    with open(results_file, 'w') as f:
        f.write("Analysis Results\n")
        f.write("================\n\n")
        for line in results_output:
            f.write(line + "\n")

    print(f"\nAll results have been saved to: {results_file}")
    print(f"Output directory: {output_dir}")
    
    return {
        'results_file': results_file,
        'output_dir': output_dir,
        'csv_path': csv_path,
        'results_output': results_output
    }
