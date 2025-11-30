#!/usr/bin/env python3
"""
Complete model conversion pipeline: H5 -> TensorFlow.js (browser compatible)
This script handles all necessary conversions and fixes for Keras 3.x compatibility.

Usage:
    python convert_model_final.py
"""

import os
import sys
import json
import shutil
import tensorflow as tf
from tensorflow import keras
import tensorflowjs as tfjs


def convert_model():
    """Complete conversion pipeline"""

    h5_path = '../model/models/gesture_model_best.h5'
    output_path = './public/models'

    print("=" * 70)
    print("GESTURE RECOGNITION MODEL CONVERSION")
    print("=" * 70)

    # Step 1: Load and rebuild model
    print("\n[1/5] Loading model...")
    if not os.path.exists(h5_path):
        print(f"✗ Error: Model not found at {h5_path}")
        print("Please train the model first using train_model_safe.py")
        return False

    model = keras.models.load_model(h5_path)
    weights = model.get_weights()
    print("✓ Model loaded")

    # Step 2: Rebuild with explicit input layer
    print("\n[2/5] Rebuilding with explicit input layer...")
    inputs = keras.Input(shape=(15, 144), batch_size=None, name='input_1')
    x = inputs
    for layer in model.layers:
        if isinstance(layer, keras.layers.InputLayer):
            continue
        config = layer.get_config()
        layer_class = type(layer)
        new_layer = layer_class.from_config(config)
        x = new_layer(x)

    new_model = keras.Model(inputs=inputs, outputs=x, name='gesture_model')
    new_model.set_weights(weights)
    print("✓ Model rebuilt")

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
    print("\nThe model is now ready for deployment!")
    print("\nNext steps:")
    print("  1. npm run dev (to test locally)")
    print("  2. Deploy to Vercel")
    print("=" * 70)

    return True


if __name__ == '__main__':
    try:
        success = convert_model()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
