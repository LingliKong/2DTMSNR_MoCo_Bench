# 2DTM Detection and SNR Comparison

Compare 2DTM detection results and SNR across different motion correction methods for cryo-EM data.

The starfiles published in the manuscript has been included in the SampleStarFiles folder. 

Note that the package compares results per micrograph result across different methods. It matches files based on their basenames to identify corresponding micrographs. Therefore, in your star file, the micrographs to be compared must share the same basename.

To obtain the starfiles:
- After running a 2DTM search in *cis*TEM. 
- Navigate to **Assets -> MT Pkgs. -> Create**.
- Select your **Image Group** and **Match Template Job**.
- Click **Finish**.
- Locate your template_matches_package_?.star file in: Assets/TemplateMatching/ under your template match project folder.

## Citation

If you use this software, please cite:

> Lingli Kong, Ximena Zottig, Johannes Elferich, Nikolaus Grigorieff (2026) "Unbend, correction of local beam-induced sample motion in cryo-EM images using a 3D spline model", eLife 14:RP109119.  DOI: https://doi.org/10.7554/eLife.109119.3

## Requirements

- Python 3.8 or higher
- See `requirements.txt` for package dependencies

## Installation

### Option 1: Using pip

```bash
pip install -r requirements.txt
```

### Option 2: Using conda/mamba

```bash
conda create -n detection_comparison python=3.9
conda activate detection_comparison
pip install -r requirements.txt
```

## Required Packages

- **numpy** (≥1.20.0): Numerical computations
- **pandas** (≥1.3.0): Data manipulation
- **scipy** (≥1.7.0): Scientific computing (Hungarian algorithm, distance calculations)
- **starfile** (≥0.4.0): Reading/writing STAR files
- **matplotlib** (≥3.4.0): Plotting and visualization

## Usage

### Interactive Mode

Run the script and follow the prompts:

```bash
python3 Compare_2DTM_Detections_and_SNR.py
```
- If the micrographs aligned by CryoSPARC have inverted Y coordinates, the script will prompt you to flip the CryoSPARC coordinates accordingly. The Y dimension is expressed in angstrom (Å).  

## Command-Line Arguments

- `--root`: Root folder containing dataset folders
- `--dataset`: Dataset name (e.g., bacteria, lamella, yeast)
- `--methods`: List of methods to compare (e.g., Unbend MotionCor2 Warp CryoSPARC)
- `--star-files`: Optional list of STAR file names (defaults to {method}.star)
- `--baseline`: Baseline method (first in list if not specified)
- `--radius`: Matching radius for detection comparison in Å (default: 8.0)
- `--output-suffix`: Output directory suffix (default: methods_comparison)
- `--flip-cryosparc-y`: Enable Y-coordinate flipping for CryoSPARC
- `--cryosparc-dim-y`: Y dimension for CryoSPARC coordinate flipping
- `--no-prompt`: Non-interactive mode, skip all prompts

### Command-Line Mode

#### Basic usage (will prompt for flipping CryoSPARC y coordinates if detected):


```bash
python3 Compare_2DTM_Detections_and_SNR.py \
  --root ./SampleStarFiles \
  --dataset Bacteria \
  --methods Unbend MotionCor2 Warp
```

#### Custom STAR file names:

```bash
python3 Compare_2DTM_Detections_and_SNR.py \
  --root ./SampleStarFiles \
  --dataset Bacteria \
  --methods Unbend MotionCor2 CryoSPARC \
  --star-files Unbend_apix1.5.star MotionCor2_apix1.5.star CryoSPARC_apix1.5.star
```

#### Non-interactive mode (no prompts, CryoSPARC y coordinates will not be flipped):

```bash
python3 Compare_2DTM_Detections_and_SNR.py \
  --root ./SampleStarFiles \
  --dataset Bacteria \
  --methods Unbend MotionCor2 CryoSPARC \
  --star-files Unbend_apix1.5.star MotionCor2_apix1.5.star CryoSPARC_apix1.5.star \
  --no-prompt
```

#### With CryoSPARC Y-coordinate flipping:

```bash
python3 Compare_2DTM_Detections_and_SNR.py \
  --root ./SampleStarFiles \
  --dataset Bacteria \
  --methods Unbend MotionCor2 CryoSPARC \
  --star-files Unbend_apix1.5.star MotionCor2_apix1.5.star CryoSPARC_apix1.5.star \
  --flip-cryosparc-y \
  --cryosparc-dim-y 4309.5
```



## Output

The script generates:

1. **Analysis results** (`analysis_results.txt`): Detailed statistics
2. **Statistics CSV** (`{dataset}_statistics.csv`): Summary table
3. **Figures**:
   - Ranked score difference plots (PDF/PNG)
   - Score distribution histograms (PDF/PNG)
   - Detection count box plots (PDF/PNG)

All outputs are saved to: `{root}/{dataset}/Figures/{output_suffix}/`

## Dataset Configuration

Predefined Y-dimensions for coordinate transformation:
- lamella: 3396.0
- cell_edge: 5442.0
- cell_lysate: 3396.0
- bacteria: 4309.5
- yeast: 4338.0

For custom datasets, you'll be prompted to enter the Y dimension manually when using CryoSPARC.

## License

This project is licensed under the [Janelia Research Campus Software License](https://www.janelia.org/open-science/software-licensing). See the [LICENSE](LICENSE) file for details.

Copyright © 2026, Howard Hughes Medical Institute. All rights reserved.

## Author

Lingli Kong, UMASS Chan Medical School


