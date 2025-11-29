"""
Delete the most recent N sequences for a specific gesture
Useful for removing bad data or mistakes
"""

import os
import shutil
from datetime import datetime
from config import DATA_PATH, GESTURES


def get_sequence_info(gesture):
    """
    Get all sequences for a gesture with their creation times

    Returns:
        list of tuples: (sequence_id, creation_time, folder_path)
    """
    gesture_path = os.path.join(DATA_PATH, gesture)

    if not os.path.exists(gesture_path):
        return []

    sequences = []
    for seq_dir in os.listdir(gesture_path):
        seq_path = os.path.join(gesture_path, seq_dir)
        if os.path.isdir(seq_path):
            # Get folder creation time
            ctime = os.path.getctime(seq_path)
            sequences.append((seq_dir, ctime, seq_path))

    # Sort by creation time (newest first)
    sequences.sort(key=lambda x: x[1], reverse=True)

    return sequences


def format_time(timestamp):
    """Format timestamp for display"""
    return datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')


def main():
    """Interactive data deletion"""

    print("=" * 70)
    print("DELETE RECENT GESTURE DATA")
    print("=" * 70)
    print()

    # Show gestures with counts
    print("Available gestures:\n")
    for i, gesture in enumerate(GESTURES, 1):
        gesture_path = os.path.join(DATA_PATH, gesture)
        if os.path.exists(gesture_path):
            count = len([d for d in os.listdir(gesture_path)
                        if os.path.isdir(os.path.join(gesture_path, d))])
        else:
            count = 0
        print(f"  [{i}] {gesture:15s} - {count} sequences")

    print("\n" + "=" * 70)

    # Select gesture
    while True:
        choice = input("\nEnter gesture number (or 'q' to quit): ").strip()

        if choice.lower() == 'q':
            print("\nCancelled")
            return

        try:
            idx = int(choice) - 1
            if 0 <= idx < len(GESTURES):
                selected_gesture = GESTURES[idx]
                break
            else:
                print(f"Invalid choice. Enter 1-{len(GESTURES)}")
        except ValueError:
            print("Invalid input. Enter a number or 'q'")

    # Get sequences
    sequences = get_sequence_info(selected_gesture)

    if not sequences:
        print(f"\n✗ No data found for '{selected_gesture}'")
        return

    print(f"\n{'=' * 70}")
    print(f"GESTURE: {selected_gesture.upper()}")
    print(f"Total sequences: {len(sequences)}")
    print("=" * 70)

    # Show recent sequences
    print("\nMost recent sequences (newest first):\n")
    display_count = min(10, len(sequences))
    for i, (seq_id, ctime, _) in enumerate(sequences[:display_count], 1):
        time_str = format_time(ctime)
        # Show first 8 chars of UUID or full if short
        display_id = seq_id[:8] + "..." if len(seq_id) > 12 else seq_id
        print(f"  {i:2d}. {display_id:15s} - {time_str}")

    if len(sequences) > display_count:
        print(f"  ... and {len(sequences) - display_count} more")

    # Ask how many to delete
    print(f"\n{'=' * 70}")
    print(f"How many of the MOST RECENT sequences to delete?")
    print(f"  - You have {len(sequences)} total sequences")
    print(f"  - Enter a number between 1 and {len(sequences)}")
    print(f"  - This will delete the N newest sequences")

    while True:
        count_input = input(f"\nNumber to delete (or 'q' to cancel): ").strip()

        if count_input.lower() == 'q':
            print("\nCancelled")
            return

        try:
            delete_count = int(count_input)
            if 1 <= delete_count <= len(sequences):
                break
            else:
                print(f"Invalid. Enter 1-{len(sequences)}")
        except ValueError:
            print("Invalid input. Enter a number or 'q'")

    # Show what will be deleted
    print(f"\n{'=' * 70}")
    print(f"⚠️  WARNING: About to delete {delete_count} sequences")
    print("=" * 70)
    print("\nSequences to be deleted:\n")

    to_delete = sequences[:delete_count]
    for i, (seq_id, ctime, seq_path) in enumerate(to_delete, 1):
        time_str = format_time(ctime)
        display_id = seq_id[:8] + "..." if len(seq_id) > 12 else seq_id
        print(f"  {i:2d}. {display_id:15s} - {time_str}")

    remaining = len(sequences) - delete_count
    print(f"\nAfter deletion: {remaining} sequences will remain")

    # Confirm
    print(f"\n{'=' * 70}")
    confirm = input("⚠️  Type 'DELETE' to confirm (or anything else to cancel): ").strip()

    if confirm != 'DELETE':
        print("\n✗ Cancelled - no data was deleted")
        return

    # Delete sequences
    print(f"\nDeleting {delete_count} sequences...")
    deleted = 0
    failed = 0

    for seq_id, ctime, seq_path in to_delete:
        try:
            shutil.rmtree(seq_path)
            deleted += 1
            display_id = seq_id[:8] + "..." if len(seq_id) > 12 else seq_id
            print(f"  ✓ Deleted {display_id}")
        except Exception as e:
            failed += 1
            print(f"  ✗ Failed to delete {seq_id}: {e}")

    # Summary
    print(f"\n{'=' * 70}")
    print("✓ DELETION COMPLETE")
    print("=" * 70)
    print(f"  Deleted: {deleted} sequences")
    if failed > 0:
        print(f"  Failed: {failed} sequences")

    # Show final count
    final_sequences = get_sequence_info(selected_gesture)
    print(f"\n'{selected_gesture}' now has {len(final_sequences)} sequences")

    print("\nℹ️  Remember to retrain your model if you want to use the updated data")


if __name__ == "__main__":
    main()
