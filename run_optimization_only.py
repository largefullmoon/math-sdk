"""Optimization Only Mode for 0_0_slot - Skips Simulations"""
import sys
import os
import subprocess

# Resolve paths so script works from math-sdk root or from games/0_0_slot
_script_dir = os.path.dirname(os.path.abspath(__file__))
math_sdk_path = os.path.abspath(os.path.join(_script_dir, '..', '..'))
if math_sdk_path not in sys.path:
    sys.path.insert(0, math_sdk_path)
if _script_dir not in sys.path:
    sys.path.insert(0, _script_dir)

from gamestate import GameState
from game_config import GameConfig
from game_optimization import OptimizationSetup
from optimization_program.run_script import OptimizationExecution
from src.write_data.write_configs import generate_configs

if __name__ == "__main__":
    
    # Optimization configuration
    rust_threads = 20
    verbose = True
    
    # Modes to optimize
    target_modes = ["base", "bonus", "buffed"]
    
    if verbose:
        print("=" * 80)
        print("OPTIMIZATION ONLY MODE (0_0_slot)")
        print("=" * 80)
        print("This script will ONLY run optimization (skips simulations).")
        print("Make sure simulation results already exist!")
        print("=" * 80)
        print()

    config = GameConfig()
    gamestate = GameState(config)
    
    # Initialize optimization setup
    if verbose:
        print("Initializing optimization setup...")
    optimization_setup_class = OptimizationSetup(config)
    
    if verbose:
        print(f"Game ID: {config.game_id}")
        print(f"Max Win (wincap): {config.wincap:,}x")
        print("Modes to optimize:", target_modes)
        print("=" * 80)
        print("\nRunning optimization algorithm to balance RTP...")
        print("=" * 80)
        print()

    # Generate configs (required before optimization)
    # This generates BE/FE configs and importantly ensures lookup tables exist
    print("Generating configuration files...")
    generate_configs(gamestate)
    
    # Run Optimization
    try:
        OptimizationExecution().run_all_modes(config, target_modes, rust_threads)
        
        # Regenerate Configs (to update with optimized results)
        print("Regenerating configuration files with results...")
        generate_configs(gamestate)
        
        if verbose:
            print("\n" + "=" * 80)
            print("Optimization completed successfully!")
            print("=" * 80)

    except (FileNotFoundError, subprocess.CalledProcessError, Exception) as e:
        print("\n" + "=" * 80)
        print("WARNING: Optimization failed!")
        print("=" * 80)
        print(f"Error: {e}")
        print("\nOptimization requires:")
        print("  1. Rust installed (https://win.rustup.rs/x86_64)")
        print("  2. GNU toolchain or C++ Build Tools installed")
        print("  3. Optimization binary built: cd optimization_program && cargo build --release")
        print("\nSee: INSTALL_RUST_GNU_TOOLCHAIN.md for installation guide")
        print("=" * 80)
        raise
    
    print("\nDone!")
