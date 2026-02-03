"""
2DTM Detection and SNR Comparison Package

This package provides tools for comparing different motion correction methods
by analyzing 2DTM detection results.
"""

__version__ = "1.0.0"
__author__ = "Lingli Kong, UMASS Chan Medical School"

from .config import LABEL_COLOR_MAP, DATASET_DIM_Y, get_dim_y
from .data_processing import match_detections, calculate_statistics
from .visualization import (
    plot_combined_ranked_score_diff,
    plot_combined_score_hist,
    plot_combined_counts_boxplot
)
from .analysis import run_analysis

__all__ = [
    'LABEL_COLOR_MAP',
    'DATASET_DIM_Y',
    'get_dim_y',
    'match_detections',
    'calculate_statistics',
    'plot_combined_ranked_score_diff',
    'plot_combined_score_hist',
    'plot_combined_counts_boxplot',
    'run_analysis'
]
