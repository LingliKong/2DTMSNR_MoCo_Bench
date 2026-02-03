"""
Command-line interface for detection comparison.
"""
import os
import sys
import argparse

from .config import get_dim_y, DATASET_DIM_Y


def parse_arguments():
    """Parse command-line arguments for interactive configuration."""
    parser = argparse.ArgumentParser(
        description="Compare 2DTM detection results across different motion correction methods.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode (prompts for all inputs)
  python Compare_2DTM_Detections_and_SNR.py
  
  # Specify custom star file names
  python Compare_2DTM_Detections_and_SNR.py --root /path/to/datafolder/ \\
                  --dataset bacteria \\
                  --methods Unbend MotionCor2 CryoSPARC \\
                  --star-files Unbend.star MotionCor2_apix1.5.star CryoSPARC_bin_2_apix1.5.star
                  --flip-cryosparc-y 
                  --cryosparc-dim-y 4309.5 
        """
    )
    
    parser.add_argument('--root', type=str, 
                       help='Root folder containing dataset folders')
    parser.add_argument('--dataset', type=str,
                       help='Dataset name (e.g., bacteria, lamella, yeast)')
    parser.add_argument('--methods', nargs='+',
                       help='List of methods to compare (e.g., Unbend MotionCor2 Warp CryoSPARC)')
    parser.add_argument('--star-files', nargs='+',
                       help='List of star file names (optional, defaults to {method}_apix1.5.star)')
    parser.add_argument('--baseline', type=str,
                       help='Baseline method (first in list if not specified)')
    parser.add_argument('--radius', type=float, default=8.0,
                       help='Matching radius for detection comparison (Å) (default: 8.0)')
    parser.add_argument('--output-suffix', type=str, default='methods_comparison',
                       help='Output directory suffix (default: methods_comparison)')
    parser.add_argument('--flip-cryosparc-y', action='store_true',
                       help='Flip Y coordinates for CryoSPARC method')
    parser.add_argument('--cryosparc-dim-y', type=float,
                       help='Y dimension for CryoSPARC coordinate flipping (overrides dataset default)')
    parser.add_argument('--no-prompt', action='store_true',
                       help='Non-interactive mode: skip all prompts (disables CryoSPARC flipping by default)')
    
    return parser.parse_args()


def interactive_config():
    """Interactively configure the analysis parameters."""
    print("\n" + "="*70)
    print("2DTM Detection and 2DTM SNR Comparison - Interactive Configuration")
    print("="*70 + "\n")
    
    # Root folder
    default_root = "./SampleStarFiles/"
    root_folder = input(f"Enter root folder path [{default_root}]: ").strip()
    if not root_folder:
        root_folder = default_root
    
    # List available datasets
    if os.path.exists(root_folder):
        available = [d for d in os.listdir(root_folder) 
                    if os.path.isdir(os.path.join(root_folder, d))]
        if available:
            print(f"\nAvailable datasets: {', '.join(available)}")
    
    # Dataset name
    dataset_folder_name = input("Enter dataset folder name (e.g., Bacteria): ").strip()
    if not dataset_folder_name:
        print("Error: Dataset folder name is required!")
        sys.exit(1)
    
    # Dataset type (for potential dim_y lookup later)
    dataset_name = dataset_folder_name.lower()
    
    # Star file directory
    main_path = os.path.join(root_folder, dataset_folder_name, "StarFile")
    print(f"\nStar files directory: {main_path}")
    
    # List available star files
    if os.path.exists(main_path):
        star_files = [f for f in os.listdir(main_path) if f.endswith('.star')]
        if star_files:
            print(f"Available star files: {', '.join(star_files)}")
    
    # Methods to compare
    print("\nEnter methods to compare (one per line, empty line to finish):")
    print("Format: method_name [star_filename]")
    print("Example: Unbend Unbend.star")
    
    methods = []
    labels = []
    while True:
        line = input(f"Method {len(methods)+1} (or press Enter to finish): ").strip()
        if not line:
            break
        parts = line.split(maxsplit=1)
        if len(parts) == 2:
            label, filename = parts
            labels.append(label)
            methods.append(os.path.join(main_path, filename))
        elif len(parts) == 1:
            label = parts[0]
            filename = f"{label}.star"
            labels.append(label)
            methods.append(os.path.join(main_path, filename))
    
    if len(methods) < 2:
        print("Error: At least 2 methods are required for comparison!")
        sys.exit(1)
    
    # Check if CryoSPARC is in the methods and ask about y-coordinate flipping
    flip_cryosparc_y = False
    cryosparc_dim_y = None
    dim_y = None
    
    if any('cryosparc' in label.lower() for label in labels):
        print("\n" + "-"*70)
        print("CryoSPARC method detected!")
        print("-"*70)
        
        flip_input = input("Do you need to flip Y coordinates for CryoSPARC? [y/N]: ").strip().lower()
        if flip_input == 'y' or flip_input == 'yes':
            flip_cryosparc_y = True
            
            # Now ask for dim_y since flipping is needed
            # First check if dataset_name is in the dictionary
            dim_y = get_dim_y(dataset_name)
            
            if dim_y is None:
                # Dataset not found in dictionary, ask for manual input
                print(f"\nDataset type '{dataset_name}' not found in predefined list.")
                print(f"Available dataset types: {', '.join(DATASET_DIM_Y.keys())}")
                dim_y_input = input("Enter Y dimension value manually: ").strip()
                if dim_y_input:
                    try:
                        dim_y = float(dim_y_input)
                        print(f"Using Y dimension: {dim_y}")
                    except ValueError:
                        print("Error: Invalid Y dimension value!")
                        sys.exit(1)
                else:
                    print("Error: Y dimension is required for CryoSPARC coordinate flipping!")
                    sys.exit(1)
                cryosparc_dim_y = dim_y
            else:
                # Dataset found in dictionary
                print(f"\nDataset type '{dataset_name}' found. Y dimension: {dim_y}")
                custom_dim = input(f"Enter custom Y dimension for CryoSPARC (or press Enter to use {dim_y}): ").strip()
                if custom_dim:
                    try:
                        cryosparc_dim_y = float(custom_dim)
                        print(f"Using custom Y dimension: {cryosparc_dim_y}")
                    except ValueError:
                        print(f"Invalid input. Using default Y dimension: {dim_y}")
                        cryosparc_dim_y = dim_y
                else:
                    cryosparc_dim_y = dim_y
                    print(f"Using Y dimension: {cryosparc_dim_y}")
            
            print(f"CryoSPARC Y coordinates will be flipped using dimension: {cryosparc_dim_y}")
        else:
            print("Y coordinate flipping disabled for CryoSPARC.")
            dim_y = 0.0  # Placeholder since flipping is not needed
    else:
        # No CryoSPARC, set a default dim_y (won't be used but needed for return value)
        dim_y = 0.0  # Placeholder since it won't be used
    
    # Output directory
    output_suffix = input("\nOutput directory suffix [all_methods_comparison]: ").strip()
    if not output_suffix:
        output_suffix = "all_methods_comparison"
    output_dir = os.path.join(root_folder, dataset_folder_name, f"Figures/{output_suffix}")
    
    # Matching radius
    radius_input = input("Matching radius for detection comparison (Å) [8.0]: ").strip()
    radius = float(radius_input) if radius_input else 8.0
    
    # Display configuration summary
    print("\n" + "="*70)
    print("Configuration Summary:")
    print("="*70)
    print(f"Root folder: {root_folder}")
    print(f"Dataset: {dataset_folder_name} (type: {dataset_name})")
    print(f"Baseline method: {labels[0]}")
    print(f"Comparison methods: {', '.join(labels[1:])}")
    print(f"Output directory: {output_dir}")
    print(f"Matching radius: {radius}")
    if flip_cryosparc_y:
        print(f"CryoSPARC Y-flip: Enabled (dim_y={cryosparc_dim_y})")
    print("="*70 + "\n")
    
    confirm = input("Proceed with this configuration? [Y/n]: ").strip().lower()
    if confirm and confirm != 'y':
        print("Aborted.")
        sys.exit(0)
    
    return {
        'root_folder': root_folder,
        'dataset_folder_name': dataset_folder_name,
        'dataset_name': dataset_name,
        'dim_y': dim_y,
        'main_path': main_path,
        'methods': methods,
        'labels': labels,
        'output_dir': output_dir,
        'radius': radius,
        'flip_cryosparc_y': flip_cryosparc_y,
        'cryosparc_dim_y': cryosparc_dim_y
    }


def config_from_args(args):
    """Configure analysis from command-line arguments."""
    if not args.root or not args.dataset or not args.methods:
        return None
    
    root_folder = args.root
    dataset_folder_name = args.dataset
    dataset_name = args.dataset.lower()
    
    main_path = os.path.join(root_folder, dataset_folder_name, "StarFile")
    
    # Build method paths
    labels = args.methods
    
    # Handle star file names
    if args.star_files:
        if len(args.star_files) != len(args.methods):
            print(f"Error: Number of star files ({len(args.star_files)}) must match number of methods ({len(args.methods)})")
            sys.exit(1)
        methods = [os.path.join(main_path, f) for f in args.star_files]
    else:
        # Default: construct from method names
        methods = [os.path.join(main_path, f"{label}.star") for label in labels]
    
    # Reorder if baseline specified
    if args.baseline and args.baseline in labels:
        idx = labels.index(args.baseline)
        labels = [labels[idx]] + labels[:idx] + labels[idx+1:]
        methods = [methods[idx]] + methods[:idx] + methods[idx+1:]
    
    output_dir = os.path.join(root_folder, dataset_folder_name, f"Figures/{args.output_suffix}")
    
    # Handle CryoSPARC y-coordinate flipping
    flip_cryosparc_y = args.flip_cryosparc_y
    cryosparc_dim_y = None
    dim_y = None
    
    # Check if CryoSPARC is in methods
    has_cryosparc = any('cryosparc' in label.lower() for label in labels)
    
    if has_cryosparc:
        # Determine dim_y for CryoSPARC handling
        if args.cryosparc_dim_y:
            # User provided custom dim_y via command line
            cryosparc_dim_y = args.cryosparc_dim_y
            dim_y = cryosparc_dim_y
        elif args.flip_cryosparc_y:
            # User wants to flip but didn't provide dim_y, try to get from dictionary
            dim_y = get_dim_y(dataset_name)
            if dim_y is None:
                print(f"Error: Unknown dataset type '{dataset_name}'")
                print(f"Available types: {', '.join(DATASET_DIM_Y.keys())}")
                print("Please provide --cryosparc-dim-y when using --flip-cryosparc-y with unknown dataset types")
                sys.exit(1)
            cryosparc_dim_y = dim_y
        elif args.no_prompt:
            # Non-interactive mode: skip prompts, don't flip
            print("Non-interactive mode: CryoSPARC Y coordinate flipping disabled.")
            flip_cryosparc_y = False
            dim_y = 0.0  # Placeholder
        else:
            # Prompt user interactively
            print("\n" + "-"*70)
            print("CryoSPARC method detected!")
            print("-"*70)
            flip_input = input("Do you need to flip Y coordinates for CryoSPARC? [y/N]: ").strip().lower()
            if flip_input == 'y' or flip_input == 'yes':
                flip_cryosparc_y = True
                
                # Check if dataset is in dictionary
                dim_y = get_dim_y(dataset_name)
                
                if dim_y is None:
                    # Dataset not found, ask for manual input
                    print(f"\nDataset type '{dataset_name}' not found in predefined list.")
                    print(f"Available dataset types: {', '.join(DATASET_DIM_Y.keys())}")
                    dim_y_input = input("Enter Y dimension value manually: ").strip()
                    if dim_y_input:
                        try:
                            dim_y = float(dim_y_input)
                            print(f"Using Y dimension: {dim_y}")
                        except ValueError:
                            print("Error: Invalid Y dimension value!")
                            sys.exit(1)
                    else:
                        print("Error: Y dimension is required for CryoSPARC coordinate flipping!")
                        sys.exit(1)
                    cryosparc_dim_y = dim_y
                else:
                    # Dataset found in dictionary
                    print(f"\nDataset type '{dataset_name}' found. Y dimension: {dim_y}")
                    custom_dim = input(f"Enter custom Y dimension for CryoSPARC (or press Enter to use {dim_y}): ").strip()
                    if custom_dim:
                        try:
                            cryosparc_dim_y = float(custom_dim)
                            print(f"Using custom Y dimension: {cryosparc_dim_y}")
                        except ValueError:
                            print(f"Invalid input. Using default Y dimension: {dim_y}")
                            cryosparc_dim_y = dim_y
                    else:
                        cryosparc_dim_y = dim_y
                        print(f"Using Y dimension: {cryosparc_dim_y}")
                
                print(f"CryoSPARC Y coordinates will be flipped using dimension: {cryosparc_dim_y}")
            else:
                print("Y coordinate flipping disabled for CryoSPARC.")
                dim_y = 0.0  # Placeholder
    else:
        # No CryoSPARC, set placeholder
        dim_y = 0.0
    
    return {
        'root_folder': root_folder,
        'dataset_folder_name': dataset_folder_name,
        'dataset_name': dataset_name,
        'dim_y': dim_y,
        'main_path': main_path,
        'methods': methods,
        'labels': labels,
        'output_dir': output_dir,
        'radius': args.radius,
        'flip_cryosparc_y': flip_cryosparc_y,
        'cryosparc_dim_y': cryosparc_dim_y
    }
