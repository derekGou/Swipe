#!/usr/bin/env python3
"""
Complete model conversion pipeline: H5 -> TensorFlow.js (browser compatible)
Automatically finds the most recent model in the models directory and converts it.

Usage:
    python convert_model.py
"""

import os
import sys
import json
import shutil
import glob
from datetime import datetime
import tensorflow as tf
from tensorflow import keras
import tensorflowjs as tfjs


def find_most_recent_model():
    """
    Find the most recent gesture_model_best.h5 file
    Checks both root models/ directory and backup folders

    Returns:
        str: Path to most recent model, or None if not found
    """
    models_dir = 'models'

    # Check main model first
    main_model = os.path.join(models_dir, 'gesture_model_best.h5')

    # Also check backup directories
    backup_pattern = os.path.join(models_dir, 'backup_*', 'gesture_model_best.h5')
    backup_models = glob.glob(backup_pattern)

    # Collect all models with their modification times
    all_models = []

    if os.path.exists(main_model):
        all_models.append((main_model, os.path.getmtime(main_model)))

    for model_path in backup_models:
        all_models.append((model_path, os.path.getmtime(model_path)))

    if not all_models:
        return None

    # Sort by modification time (most recent first)
    all_models.sort(key=lambda x: x[1], reverse=True)

    return all_models[0][0]


def convert_single_model(h5_path, output_dir, num_classes=6):
    """
    Convert a single H5 model to TensorFlow.js format

    Args:
        h5_path: Path to .h5 model file
        output_dir: Directory to save converted model
        num_classes: Number of output classes (5 for navigation, 3 for zoomed, 6 for legacy)

    Returns:
        bool: True if conversion successful
    """
    if not os.path.exists(h5_path):
        print(f"✗ Error: Model not found at {h5_path}")
        return False

    output_path = output_dir

    print("=" * 70)
    print("GESTURE RECOGNITION MODEL CONVERSION")
    print("=" * 70)
    print(f"\nUsing model: {h5_path}")

    # Show model timestamp
    mtime = os.path.getmtime(h5_path)
    mtime_str = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M:%S")
    print(f"Last modified: {mtime_str}")

    # Step 1 & 2: Load model architecture manually and load weights
    print("\n[1/2] Loading model and rebuilding...")
    if not os.path.exists(h5_path):
        print(f"✗ Error: Model not found at {h5_path}")
        print("Please train the model first using train_model_safe.py")
        return False

    # Build model architecture manually (matching the training script)
    # Input: (15, 144) - 15 frames, 144 features per frame
    inputs = keras.Input(shape=(15, 144), batch_size=None, name='input_1')

    # LSTM layers (matching train_model_safe.py)
    x = keras.layers.LSTM(64, return_sequences=True, activation='relu', name='lstm')(inputs)
    x = keras.layers.Dropout(0.2, name='dropout')(x)
    x = keras.layers.LSTM(64, return_sequences=False, activation='relu', name='lstm_1')(x)
    x = keras.layers.Dropout(0.2, name='dropout_1')(x)

    # Dense layers
    x = keras.layers.Dense(32, activation='relu', name='dense')(x)
    x = keras.layers.Dropout(0.2, name='dropout_2')(x)
    outputs = keras.layers.Dense(num_classes, activation='softmax', name='dense_1')(x)

    new_model = keras.Model(inputs=inputs, outputs=outputs, name='gesture_model')

    # Load weights from the H5 file
    new_model.load_weights(h5_path)
    print(f"✓ Model architecture rebuilt ({num_classes} classes) and weights loaded")

    # Step 3: Convert to TensorFlow.js
    print("\n[3/5] Converting to TensorFlow.js...")
    if os.path.exists(output_path):
        shutil.rmtree(output_path)
    os.makedirs(output_path, exist_ok=True)

    tfjs.converters.save_keras_model(new_model, output_path)
    print("✓ Converted to TensorFlow.js")

    # Step 4: Fix model.json for TensorFlow.js compatibility
    print("\n[4/5] Fixing model.json for browser compatibility...")
    model_json_path = os.path.join(output_path, 'model.json')

    with open(model_json_path, 'r') as f:
        model_data = json.load(f)

    # Fix version
    model_data['generatedBy'] = 'keras v2.11.0'
    model_data['modelTopology']['keras_version'] = '2.11.0'

    config = model_data['modelTopology']['model_config']['config']
    layers = config['layers']

    # Remove Sequential-level dtype
    if 'dtype' in config:
        del config['dtype']

    fixes = 0
    for layer in layers:
        layer_config = layer.get('config', {})

        # Fix InputLayer
        if layer['class_name'] == 'InputLayer':
            if 'batch_shape' in layer_config:
                layer_config['batchInputShape'] = layer_config.pop('batch_shape')
            if 'inputShape' in layer_config:
                del layer_config['inputShape']
            fixes += 1

        # Remove dtype objects
        if 'dtype' in layer_config and isinstance(layer_config['dtype'], dict):
            del layer_config['dtype']

        # Fix inbound_nodes (Keras 3 -> TFjs format)
        if 'inbound_nodes' in layer and layer['inbound_nodes']:
            nodes = layer['inbound_nodes']
            if isinstance(nodes[0], dict) and 'args' in nodes[0]:
                new_nodes = []
                for node in nodes:
                    if 'args' in node:
                        tensor_info = node['args'][0]
                        if isinstance(tensor_info, dict):
                            keras_history = tensor_info.get('config', {}).get('keras_history')
                            if keras_history:
                                new_nodes.append([keras_history])
                if new_nodes:
                    layer['inbound_nodes'] = new_nodes
                    fixes += 1

        # Remove Keras 3 metadata from initializers
        for key in list(layer_config.keys()):
            if 'initializer' in key or 'regularizer' in key or 'constraint' in key:
                value = layer_config[key]
                if isinstance(value, dict):
                    if 'registered_name' in value:
                        del value['registered_name']
                    if 'module' in value:
                        del value['module']

    # Fix weight names (remove 'sequential/' prefix)
    model_class = model_data['modelTopology']['model_config']['class_name']
    if model_class == 'Sequential':
        weights = model_data['weightsManifest'][0]['weights']
        for weight in weights:
            if weight['name'].startswith('sequential/'):
                weight['name'] = weight['name'].replace('sequential/', '', 1)
                fixes += 1

    print(f"✓ Applied {fixes} compatibility fixes")

    # Save fixed model.json
    with open(model_json_path, 'w') as f:
        json.dump(model_data, f)

    # Step 5: Verify
    print("\n[5/5] Verifying output...")
    files = os.listdir(output_path)
    model_json_exists = 'model.json' in files
    bin_files = [f for f in files if f.endswith('.bin')]

    if model_json_exists and bin_files:
        print(f"✓ model.json created")
        print(f"✓ {len(bin_files)} weight file(s) created")

        # Show file sizes
        for f in files:
            size_kb = os.path.getsize(os.path.join(output_path, f)) / 1024
            print(f"  - {f} ({size_kb:.1f} KB)")
    else:
        print("✗ Verification failed")
        return False

    print("\n" + "=" * 70)
    print("SUCCESS!")
    print("=" * 70)
    print(f"\nModel converted and saved to: {output_path}")
    print("\nThe model is now ready to use in the frontend!")
    print("\nNext steps:")
    print("  1. cd ../frontend")
    print("  2. npm run dev (to test locally)")
    print("  3. Deploy when ready")
    print("=" * 70)

    return True


def convert_dual_models():
    """
    Convert both navigation and zoomed models to TensorFlow.js format
    This is the main function for dual-model deployment
    """
    models_dir = 'models'

    # Model configurations
    models_config = [
        {
            'name': 'Navigation',
            'h5_path': os.path.join(models_dir, 'gesture_model_navigation_best.h5'),
            'output_path': '../frontend/public/models/navigation',
            'num_classes': 5,
        },
        {
            'name': 'Zoomed',
            'h5_path': os.path.join(models_dir, 'gesture_model_zoomed_best.h5'),
            'output_path': '../frontend/public/models/zoomed',
            'num_classes': 3,
        },
    ]

    print("\n" + "=" * 70)
    print("DUAL-MODEL CONVERSION FOR GESTURE RECOGNITION")
    print("=" * 70)
    print("\nConverting both navigation and zoomed models...")
    print()

    results = {}
    for config in models_config:
        print(f"\n{'='*70}")
        print(f"Converting {config['name']} Model")
        print(f"{'='*70}")

        if not os.path.exists(config['h5_path']):
            print(f"✗ Warning: {config['name']} model not found at {config['h5_path']}")
            print(f"  Skipping {config['name']} model conversion...")
            results[config['name']] = False
            continue

        success = convert_single_model(
            h5_path=config['h5_path'],
            output_dir=config['output_path'],
            num_classes=config['num_classes']
        )
        results[config['name']] = success

    # Summary
    print("\n" + "=" * 70)
    print("DUAL-MODEL CONVERSION SUMMARY")
    print("=" * 70)

    all_successful = all(results.values())

    for model_name, success in results.items():
        status = "✓ SUCCESS" if success else "✗ FAILED"
        print(f"{model_name} Model: {status}")

    if all_successful:
        print("\n✓ All models converted successfully!")
        print("\nOutput directories:")
        print("  - Navigation model: frontend/public/models/navigation/")
        print("  - Zoomed model: frontend/public/models/zoomed/")
        print("\nThe frontend can now load both models for context-aware gesture recognition!")
    else:
        print("\n⚠ Some models failed to convert. Check the output above for details.")

    print("=" * 70)

    return all_successful


def convert_model():
    """
    Legacy function - converts most recent model to default location
    Kept for backward compatibility
    """
    # Find the most recent model
    h5_path = find_most_recent_model()

    if h5_path is None:
        print("✗ Error: No model found in models/ directory")
        print("Please train a model first using train_model_safe.py")
        return False

    return convert_single_model(h5_path, '../frontend/public/models', num_classes=6)


if __name__ == '__main__':
    try:
        # Check if user wants dual model conversion
        if len(sys.argv) > 1 and sys.argv[1] == '--dual':
            success = convert_dual_models()
        else:
            # Default: try dual model conversion, fall back to legacy if needed
            print("Attempting dual-model conversion...")
            print("(Use --dual flag to force dual-model mode, or run without flags for legacy mode)\n")
            success = convert_dual_models()

        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
