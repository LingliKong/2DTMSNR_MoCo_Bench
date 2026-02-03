#!/usr/bin/env python3
# %%
"""
2DTM Detection and SNR Comparison Script 

This script compares different motion correction methods by analyzing 2DTM detection results.
It generates publication-quality figures showing SNR differences, score distributions, and detection counts.

Publication: Unbend: Correction of local beam-induced sample motion in cryo-EM images using a 3D spline model
DOI: https://doi.org/10.7554/eLife.109119.1

Usage:
    # Interactive mode
    python Compare_2DTM_Detections_and_SNR.py
    
    # Command-line mode (semi interactive)
    python Compare_2DTM_Detections_and_SNR.py --root /path/to/data --dataset bacteria --methods Unbend MotionCor2 Warp CryoSPARC --star-files Unbend_apix1.5.star MotionCor2_apix1.5.star Warp_apix1.5.star CryoSPARC_apix1.5.star

    # Command-line mode 
    # flip y dimension version: 
        python Compare_2DTM_Detections_and_SNR.py --root /path/to/data --dataset bacteria --methods Unbend MotionCor2 Warp CryoSPARC --star-files Unbend_apix1.5.star MotionCor2_apix1.5.star Warp_apix1.5.star CryoSPARC_apix1.5.star --flip-cryosparc-y --cryosparc-dim-y 4309.5
    # no flip version:          
        python Compare_2DTM_Detections_and_SNR.py --root /path/to/data --dataset bacteria --methods Unbend MotionCor2 Warp CryoSPARC --star-files Unbend_apix1.5.star MotionCor2_apix1.5.star Warp_apix1.5.star CryoSPARC_apix1.5.star --no-prompt

"""

from detection_comparison.cli import parse_arguments, interactive_config, config_from_args
from detection_comparison.analysis import run_analysis


def main():
    """Main entry point for the detection comparison script."""
    # Parse command-line arguments
    args = parse_arguments()
    
    # Get configuration (from args or interactive)
    config = config_from_args(args)
    if config is None:
        config = interactive_config()
    
    # Run analysis
    run_analysis(config)


if __name__ == "__main__":
    main()

# %%
