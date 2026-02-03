# Detection Comparison Package

A modular Python package for comparing 2DTM detection results across different motion correction methods.

## Package Structure

```
detection_comparison/
├── __init__.py           # Package initialization and exports
├── config.py             # Configuration constants (colors, dimensions)
├── utils.py              # Utility functions (file operations, counting)
├── data_processing.py    # Data processing functions (matching, statistics)
├── visualization.py      # Plotting functions (ranked diff, histograms, boxplots)
├── analysis.py           # Main analysis workflow
├── cli.py                # Command-line interface and configuration
└── README.md             # This file
```

## Module Descriptions

### `config.py`
- **Purpose**: Store configuration constants
- **Contents**:
  - `FIGSIZE_SUB`: Figure size constants
  - `LABEL_COLOR_MAP`: Color mapping for methods
  - `DATASET_DIM_Y`: Y-dimension mapping for datasets
  - `get_dim_y()`: Get Y-dimension for a dataset

### `utils.py`
- **Purpose**: General utility functions
- **Functions**:
  - `ensure_dir()`: Create directories
  - `safe_basename()`: Safe basename extraction
  - `count_per_file()`: Count detections per file

### `data_processing.py`
- **Purpose**: Data processing and statistics
- **Functions**:
  - `match_detections()`: Match detections between two datasets
  - `calculate_statistics()`: Calculate comparison statistics
  - `save_statistics_to_csv()`: Export statistics to CSV

### `visualization.py`
- **Purpose**: Plotting and visualization
- **Functions**:
  - `set_publication_style()`: Set matplotlib style
  - `make_lightdark_cmap()`: Create custom colormaps
  - `plot_combined_ranked_score_diff()`: Plot ranked score differences
  - `plot_combined_score_hist()`: Plot score histograms
  - `plot_combined_counts_boxplot()`: Plot detection count boxplots

### `analysis.py`
- **Purpose**: Main analysis workflow
- **Functions**:
  - `run_analysis()`: Complete analysis workflow

### `cli.py`
- **Purpose**: Command-line interface
- **Functions**:
  - `parse_arguments()`: Parse command-line arguments
  - `interactive_config()`: Interactive configuration
  - `config_from_args()`: Configuration from arguments

## Usage

### As a Package

```python
from detection_comparison.analysis import run_analysis
from detection_comparison.cli import interactive_config

# Get configuration interactively
config = interactive_config()

# Run analysis
results = run_analysis(config)
```

### As Individual Modules

```python
from detection_comparison.data_processing import match_detections, calculate_statistics
from detection_comparison.visualization import plot_combined_ranked_score_diff
import starfile

# Load data
df1 = starfile.read("method1.star")
df2 = starfile.read("method2.star")

# Match detections
matches, summary = match_detections(df1, df2, radius=8.0)

# Calculate statistics
stats = calculate_statistics(matches, df1, df2, "Method1", "Method2")

# Plot results
plot_combined_ranked_score_diff([matches], [("Method1", "Method2")], 
                               [stats['pct_pos']], save_path="output.pdf")
```


## Adding New Features

### Adding a New Visualization

1. Add the plotting function to `visualization.py`
2. Import it in `__init__.py`
3. Call it from `analysis.py` if needed

### Adding a New Dataset Type

1. Add the dataset to `DATASET_DIM_Y` in `config.py`
2. No other changes needed

### Adding a New Statistic

1. Add calculation to `calculate_statistics()` in `data_processing.py`
2. Update `save_statistics_to_csv()` to include it
3. Use it in `analysis.py`

## Dependencies

- numpy
- pandas
- matplotlib
- scipy
- starfile
