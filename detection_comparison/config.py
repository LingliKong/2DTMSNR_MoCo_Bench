"""
Configuration constants and functions for detection comparison.
"""

# Figure size constants
FIGSIZE_SUB = (3.0, 2.4)  # inches; consistent size for all subfigures

# Color mapping for different methods (method-consistent across datasets)
LABEL_COLOR_MAP = {
    "Unbend":     "#E45756",  # Red
    "MotionCor2": "#F58518",  # Orange
    "MotionCor3": "#54A24B",  # Green
    "Warp":       "#9EC1E6",  # Light Blue
    "CryoSPARC":  "#B279A2",  # Purple
}

# Dataset-specific Y-dimensions for coordinate transformation
DATASET_DIM_Y = {
    "mammalian_lamella":     2264 * 1.5,
    "cell_edge":             3628 * 1.5,
    "cell_lysate":           2264 * 1.5,
    "bacteria":              2873 * 1.5,
    "yeast_lamella":         2892 * 1.5
}


def get_dim_y(dataset_name):
    """
    Get Y-dimension for coordinate transformation based on dataset.
    
    Args:
        dataset_name: Name of the dataset
    
    Returns:
        Y-dimension value or None if not found
    """
    return DATASET_DIM_Y.get(dataset_name.lower(), None)
