#!/usr/bin/env python3
"""
Model Revert Script
Restores a previous model backup when regression occurs
"""

import os
import shutil
from datetime import datetime
import argparse


def revert_model(backup_dir, models_dir="models", create_backup=True):
    """
    Revert to a backed-up model

    Args:
        backup_dir: Directory containing the backup models
        models_dir: Directory where current models are stored
        create_backup: Whether to backup current models before reverting
    """

    backup_path = os.path.join(models_dir, backup_dir)

    # Verify backup directory exists
    if not os.path.exists(backup_path):
        print(f"❌ Error: Backup directory '{backup_path}' not found")
        return False

    # List files in backup
    backup_files = os.listdir(backup_path)
    model_files = [f for f in backup_files if f.endswith('.h5')]

    if not model_files:
        print(f"❌ Error: No model files found in '{backup_path}'")
        return False

    print(f"\n{'='*70}")
    print(f"MODEL REVERT")
    print(f"{'='*70}")
    print(f"Backup directory: {backup_dir}")
    print(f"Models to restore: {', '.join(model_files)}")

    # Create backup of current models if requested
    if create_backup:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        current_backup_dir = os.path.join(models_dir, f"backup_regression_{timestamp}")
        os.makedirs(current_backup_dir, exist_ok=True)

        print(f"\n📦 Backing up current (regression) models to: backup_regression_{timestamp}")
        for model_file in model_files:
            current_model = os.path.join(models_dir, model_file)
            if os.path.exists(current_model):
                shutil.copy2(current_model, os.path.join(current_backup_dir, model_file))
                print(f"  ✓ Backed up: {model_file}")

    # Restore models from backup
    print(f"\n🔄 Restoring models from backup...")
    for model_file in model_files:
        src = os.path.join(backup_path, model_file)
        dst = os.path.join(models_dir, model_file)
        shutil.copy2(src, dst)
        print(f"  ✓ Restored: {model_file}")

    print(f"\n{'='*70}")
    print(f"✓ REVERT COMPLETE")
    print(f"{'='*70}")
    print(f"Models have been restored from: {backup_dir}")

    return True


def list_backups(models_dir="models"):
    """List all available backups"""
    if not os.path.exists(models_dir):
        print(f"❌ Models directory '{models_dir}' not found")
        return

    backups = [d for d in os.listdir(models_dir) if d.startswith('backup_')]
    backups.sort(reverse=True)

    print(f"\n{'='*70}")
    print(f"AVAILABLE BACKUPS")
    print(f"{'='*70}")

    if not backups:
        print("No backups found")
        return

    for backup in backups:
        backup_path = os.path.join(models_dir, backup)
        model_files = [f for f in os.listdir(backup_path) if f.endswith('.h5')]
        print(f"\n📁 {backup}")
        print(f"   Files: {', '.join(model_files)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Revert to a previous model backup")
    parser.add_argument(
        "--backup",
        type=str,
        help="Backup directory name to restore from (e.g., backup_20251201_211240)"
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all available backups"
    )
    parser.add_argument(
        "--no-backup",
        action="store_true",
        help="Don't backup current models before reverting"
    )
    parser.add_argument(
        "--models-dir",
        type=str,
        default="models",
        help="Models directory (default: models)"
    )

    args = parser.parse_args()

    if args.list:
        list_backups(args.models_dir)
    elif args.backup:
        revert_model(
            args.backup,
            models_dir=args.models_dir,
            create_backup=not args.no_backup
        )
    else:
        # Interactive mode - use most recent backup by default
        print("No backup specified. Use --list to see available backups")
        print("\nFor the regression you mentioned, run:")
        print("  python revert_model.py --backup backup_20251201_211240")
