"""
Utility functions for detection comparison.
"""
import os


def ensure_dir(path):
    """Create directory if it doesn't exist."""
    if not os.path.exists(path):
        os.makedirs(path, exist_ok=True)


def safe_basename(s):
    """Safely extract basename from file path."""
    try:
        return os.path.basename(str(s))
    except Exception:
        return s


def count_per_file(df, filename_col="cisTEMOriginalImageFilename"):
    """
    Count detections per file.
    
    Args:
        df: DataFrame with detection data
        filename_col: Column name containing filenames
    
    Returns:
        Series with counts per file
    """
    basenames = df[filename_col].map(os.path.basename)
    counts = basenames.value_counts()
    return counts
