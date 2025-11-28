"""
Merge gesture data from multiple sources
Combines gesture data folders from different people/computers
"""

import os
import shutil
import uuid
from config import DATA_PATH, GESTURES


def is_valid_uuid(folder_name):
    """
    Check if a folder name is a valid UUID

    Args:
        folder_name: Name of the folder to validate

    Returns:
        bool: True if valid UUID, False otherwise
    """
    try:
        uuid.UUID(folder_name)
        return True
    except (ValueError, AttributeError):
        return False


def merge_data(source_folder):
    """
    Merge gesture data from source folder into main DATA_PATH

    Args:
        source_folder: Path to folder containing gesture data to merge
                      (should have same structure as DATA_PATH)

    The UUID-based naming ensures no conflicts when merging!
    """

    if not os.path.exists(source_folder):
        print(f"✗ Error: Source folder '{source_folder}' does not exist")
        return

    print("=" * 70)
    print("MERGE GESTURE DATA")
    print("=" * 70)
    print(f"\nSource: {source_folder}")
    print(f"Target: {DATA_PATH}")
    print()

    merged_count = 0
    skipped_count = 0
    converted_count = 0

    # Process each gesture
    for gesture in GESTURES:
        source_gesture_path = os.path.join(source_folder, gesture)
        target_gesture_path = os.path.join(DATA_PATH, gesture)

        if not os.path.exists(source_gesture_path):
            print(f"  ⊘ {gesture}: No data in source")
            continue

        # Create target directory if it doesn't exist
        os.makedirs(target_gesture_path, exist_ok=True)

        # Get sequence directories (should be UUID-named folders)
        sequence_dirs = [d for d in os.listdir(source_gesture_path)
                        if os.path.isdir(os.path.join(source_gesture_path, d))]

        gesture_merged = 0
        gesture_skipped = 0
        gesture_converted = 0

        for seq_id in sequence_dirs:
            source_seq_path = os.path.join(source_gesture_path, seq_id)

            # Determine target folder name
            if is_valid_uuid(seq_id):
                # Already a UUID, use as-is
                target_id = seq_id
            else:
                # Not a UUID (e.g., numerical "0", "1", "2"), convert to UUID
                target_id = str(uuid.uuid4())
                print(f"    🔄 {gesture}/{seq_id} → {target_id[:8]}... (converted to UUID)")
                gesture_converted += 1
                converted_count += 1

            target_seq_path = os.path.join(target_gesture_path, target_id)

            # Check if sequence already exists
            if os.path.exists(target_seq_path):
                print(f"    ⚠ {gesture}/{target_id[:8]}...: Already exists, skipping")
                gesture_skipped += 1
                skipped_count += 1
                continue

            # Copy the entire sequence directory with new UUID name
            shutil.copytree(source_seq_path, target_seq_path)
            gesture_merged += 1
            merged_count += 1

        if gesture_merged > 0:
            print(f"  ✓ {gesture}: Merged {gesture_merged} sequences", end='')
            if gesture_converted > 0:
                print(f" ({gesture_converted} converted to UUID)", end='')
            if gesture_skipped > 0:
                print(f" (skipped {gesture_skipped})", end='')
            print()

    print("\n" + "=" * 70)
    print(f"✓ MERGE COMPLETE")
    print(f"  Total merged: {merged_count} sequences")
    if converted_count > 0:
        print(f"  Converted: {converted_count} non-UUID folders → UUIDs")
    if skipped_count > 0:
        print(f"  Skipped: {skipped_count} duplicates")
    print("=" * 70)

    # Show final counts
    print("\nFinal data summary:")
    for gesture in GESTURES:
        gesture_path = os.path.join(DATA_PATH, gesture)
        if os.path.exists(gesture_path):
            count = len([d for d in os.listdir(gesture_path)
                        if os.path.isdir(os.path.join(gesture_path, d))])
            if count > 0:
                print(f"  {gesture:15s}: {count} sequences")


def main():
    """Interactive data merging"""

    print("=" * 70)
    print("GESTURE DATA MERGER")
    print("=" * 70)
    print()
    print("This tool merges gesture data from another computer/person")
    print("into your main gesture_data folder.")
    print()
    print("Instructions:")
    print("  1. Get the 'gesture_data' folder from your friend")
    print("  2. Place it somewhere accessible (e.g., Desktop, Documents)")
    print("  3. Enter the path to that folder below")
    print()
    print("Example paths:")
    print("  ~/Desktop/friend_gesture_data")
    print("  /Users/yourname/Downloads/gesture_data")
    print()

    source = input("Enter path to source gesture_data folder: ").strip()

    # Expand user path
    source = os.path.expanduser(source)

    if not source:
        print("\n✗ No path provided")
        return

    if not os.path.exists(source):
        print(f"\n✗ Path does not exist: {source}")
        return

    print(f"\nYou are about to merge data from:")
    print(f"  {source}")
    print(f"Into:")
    print(f"  {DATA_PATH}")
    print()

    confirm = input("Continue? (y/n): ").strip().lower()

    if confirm != 'y':
        print("\n✗ Cancelled")
        return

    print()
    merge_data(source)
    print("\nNext step: Run 'python train_model_safe.py' to train with the combined data!")


if __name__ == "__main__":
    main()
