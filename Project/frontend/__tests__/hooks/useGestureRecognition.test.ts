import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { renderHook, act, waitFor } from '@testing-library/react';
import { useGestureRecognition } from '@/hooks/useGestureRecognition';
import * as tf from '@tensorflow/tfjs';

// Mock TensorFlow.js
vi.mock('@tensorflow/tfjs', async () => {
  const actual = await vi.importActual('@tensorflow/tfjs');
  return {
    ...actual,
    loadLayersModel: vi.fn(),
    tensor3d: vi.fn(),
  };
});

interface MockTensor {
  dataSync: () => Float32Array;
  dispose: () => void;
}

interface MockModel {
  predict: (input: unknown) => MockTensor;
}

describe('useGestureRecognition', () => {
  let mockNavModel: MockModel;
  let mockZoomedModel: MockModel;
  let mockTensor: MockTensor;

  beforeEach(() => {
    // Create mock prediction tensor
    mockTensor = {
      dataSync: vi.fn(() => new Float32Array([0.1, 0.8, 0.05, 0.03, 0.02])),
      dispose: vi.fn(),
    };

    // Create mock models
    mockNavModel = {
      predict: vi.fn(() => mockTensor),
    };

    mockZoomedModel = {
      predict: vi.fn(() => ({
        dataSync: vi.fn(() => new Float32Array([0.1, 0.8, 0.1])),
        dispose: vi.fn(),
      })),
    };

    // Setup mock loadLayersModel
    vi.mocked(tf.loadLayersModel)
      .mockResolvedValueOnce(mockNavModel as unknown as tf.LayersModel)
      .mockResolvedValueOnce(mockZoomedModel as unknown as tf.LayersModel);

    // Setup mock tensor3d
    vi.mocked(tf.tensor3d).mockReturnValue({
      dispose: vi.fn(),
    } as unknown as tf.Tensor3D);
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  it('should initialize with models not loaded', () => {
    const { result } = renderHook(() => useGestureRecognition());

    expect(result.current.isModelLoaded).toBe(false);
    expect(result.current.gestureStats).toEqual({});
    expect(result.current.totalDetections).toBe(0);
  });

  it('should load both navigation and zoomed models', async () => {
    const { result } = renderHook(() => useGestureRecognition());

    await act(async () => {
      await result.current.loadModel();
    });

    await waitFor(() => {
      expect(result.current.isModelLoaded).toBe(true);
    });

    expect(tf.loadLayersModel).toHaveBeenCalledTimes(2);
    expect(tf.loadLayersModel).toHaveBeenCalledWith('/models/navigation/model.json');
    expect(tf.loadLayersModel).toHaveBeenCalledWith('/models/zoomed/model.json');
  });

  it('should initialize gesture stats after loading models', async () => {
    const { result } = renderHook(() => useGestureRecognition());

    await act(async () => {
      await result.current.loadModel();
    });

    await waitFor(() => {
      expect(Object.keys(result.current.gestureStats).length).toBeGreaterThan(0);
    });
  });

  it('should return null when models not loaded', () => {
    const { result } = renderHook(() => useGestureRecognition());
    const keypoints = new Array(144).fill(0.5);

    const gestureResult = result.current.processFrame(keypoints);

    expect(gestureResult).toBeNull();
  });

  it('should return null when keypoints length is incorrect', async () => {
    const { result } = renderHook(() => useGestureRecognition());

    await act(async () => {
      await result.current.loadModel();
    });

    const invalidKeypoints = new Array(100).fill(0.5); // Wrong length

    const gestureResult = result.current.processFrame(invalidKeypoints);

    expect(gestureResult).toBeNull();
  });

  it('should return null when sequence buffer not full', async () => {
    const { result } = renderHook(() => useGestureRecognition());

    await act(async () => {
      await result.current.loadModel();
    });

    const keypoints = new Array(144).fill(0.5);

    // Process only 10 frames (need 15)
    let gestureResult = null;
    for (let i = 0; i < 10; i++) {
      gestureResult = result.current.processFrame(keypoints);
    }

    expect(gestureResult).toBeNull();
  });

  it('should return none for low motion', async () => {
    const { result } = renderHook(() => useGestureRecognition());

    await act(async () => {
      await result.current.loadModel();
    });

    // Low motion sequence (all zeros)
    const lowMotionKeypoints = new Array(144).fill(0);

    let gestureResult = null;
    for (let i = 0; i < 15; i++) {
      gestureResult = result.current.processFrame(lowMotionKeypoints);
    }

    expect(gestureResult).not.toBeNull();
    expect(gestureResult?.gesture).toBe('none');
  });

  it.skip('should use navigation model when scale <= 1.0', async () => {
    const { result } = renderHook(() => useGestureRecognition());

    await act(async () => {
      await result.current.loadModel();
    });

    // High motion keypoints
    const keypoints1 = new Array(144).fill(0);
    const keypoints2 = new Array(144).fill(0);
    for (let i = 18; i < 144; i += 3) {
      keypoints2[i] = 0.8; // High horizontal motion
    }

    // Process 20 frames at scale 1.0 (navigation model)
    for (let i = 0; i < 20; i++) {
      result.current.processFrame(i % 2 === 0 ? keypoints1 : keypoints2, 1.0);
    }

    await waitFor(() => {
      expect(mockNavModel.predict).toHaveBeenCalled();
    });
  });

  it.skip('should switch to zoomed model when scale > 1.0', async () => {
    const { result } = renderHook(() => useGestureRecognition());

    await act(async () => {
      await result.current.loadModel();
    });

    const keypoints1 = new Array(144).fill(0);
    const keypoints2 = new Array(144).fill(0);
    for (let i = 18; i < 144; i += 3) {
      keypoints2[i] = 0.5;
    }

    // First use navigation model
    for (let i = 0; i < 20; i++) {
      result.current.processFrame(i % 2 === 0 ? keypoints1 : keypoints2, 1.0);
    }

    // Then switch to zoomed model
    for (let i = 0; i < 20; i++) {
      result.current.processFrame(i % 2 === 0 ? keypoints1 : keypoints2, 2.0);
    }

    await waitFor(() => {
      expect(mockZoomedModel.predict).toHaveBeenCalled();
    });
  });

  it('should clear sequence buffer on model switch', async () => {
    const { result } = renderHook(() => useGestureRecognition());

    await act(async () => {
      await result.current.loadModel();
    });

    const keypoints = new Array(144).fill(0.5);

    // Build up sequence with navigation model
    for (let i = 0; i < 15; i++) {
      result.current.processFrame(keypoints, 1.0);
    }

    // Switch to zoomed model - should clear buffer
    const result1 = result.current.processFrame(keypoints, 2.0);

    // Should return null because buffer was cleared
    expect(result1).toBeNull();
  });

  it.skip('should swap swipe directions (mirrored video)', async () => {
    const { result } = renderHook(() => useGestureRecognition());

    // Mock model to predict swipe_left (index 0)
    mockNavModel.predict = vi.fn(() => ({
      dataSync: () => new Float32Array([0.9, 0.05, 0.02, 0.02, 0.01]),
      dispose: vi.fn(),
    }));

    await act(async () => {
      await result.current.loadModel();
    });

    const keypoints1 = new Array(144).fill(0);
    const keypoints2 = new Array(144).fill(0);
    for (let i = 18; i < 144; i += 3) {
      keypoints2[i] = 0.8; // High horizontal motion
    }

    let gestureResult = null;
    // Process enough frames to get prediction
    for (let i = 0; i < 25; i++) {
      gestureResult = result.current.processFrame(i % 2 === 0 ? keypoints1 : keypoints2, 1.0);
    }

    // swipe_left should be swapped to swipe_right
    expect(gestureResult?.gesture).toBe('swipe_right');
  });

  it('should reset state correctly', async () => {
    const { result } = renderHook(() => useGestureRecognition());

    await act(async () => {
      await result.current.loadModel();
    });

    const keypoints = new Array(144).fill(0.5);

    // Process some frames
    for (let i = 0; i < 15; i++) {
      result.current.processFrame(keypoints);
    }

    // Reset
    act(() => {
      result.current.reset();
    });

    expect(result.current.totalDetections).toBe(0);

    // Should return null after reset (buffer cleared)
    const gestureResult = result.current.processFrame(keypoints);
    expect(gestureResult).toBeNull();
  });

  it.skip('should update stats when new gesture detected', async () => {
    const { result } = renderHook(() => useGestureRecognition());

    // Mock high confidence prediction
    mockNavModel.predict = vi.fn(() => ({
      dataSync: () => new Float32Array([0.05, 0.9, 0.02, 0.02, 0.01]), // swipe_right with 0.9 confidence
      dispose: vi.fn(),
    }));

    await act(async () => {
      await result.current.loadModel();
    });

    const keypoints1 = new Array(144).fill(0);
    const keypoints2 = new Array(144).fill(0);
    for (let i = 18; i < 144; i += 3) {
      keypoints2[i] = 0.8;
    }

    const initialTotalDetections = result.current.totalDetections;

    // Process frames to trigger detection
    for (let i = 0; i < 30; i++) {
      result.current.processFrame(i % 2 === 0 ? keypoints1 : keypoints2, 1.0);
    }

    await waitFor(() => {
      expect(result.current.totalDetections).toBeGreaterThan(initialTotalDetections);
    }, { timeout: 5000 });
  });

  it.skip('should apply cooldown after gesture detection', async () => {
    const { result } = renderHook(() => useGestureRecognition());

    mockNavModel.predict = vi.fn(() => ({
      dataSync: () => new Float32Array([0.05, 0.9, 0.02, 0.02, 0.01]),
      dispose: vi.fn(),
    }));

    await act(async () => {
      await result.current.loadModel();
    });

    const keypoints1 = new Array(144).fill(0);
    const keypoints2 = new Array(144).fill(0);
    for (let i = 18; i < 144; i += 3) {
      keypoints2[i] = 0.8;
    }

    // Process frames
    for (let i = 0; i < 50; i++) {
      result.current.processFrame(i % 2 === 0 ? keypoints1 : keypoints2, 1.0);
    }

    // totalDetections should not increase too rapidly due to cooldown
    await waitFor(() => {
      expect(result.current.totalDetections).toBeLessThan(5);
    });
  });

  it.skip('should handle model loading errors gracefully', async () => {
    const { result } = renderHook(() => useGestureRecognition());

    vi.mocked(tf.loadLayersModel).mockRejectedValueOnce(new Error('Network error'));

    await expect(result.current.loadModel()).rejects.toThrow('Failed to load gesture recognition models');
  });
});
