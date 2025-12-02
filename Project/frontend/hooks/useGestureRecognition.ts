'use client';

import { useRef, useCallback, useState } from 'react';
import * as tf from '@tensorflow/tfjs';
import { CONFIG, GESTURES, GESTURES_NAVIGATION, GESTURES_ZOOMED, ModelType } from '@/lib/types';
import { calculateMotion, validateGestureMotion } from '@/lib/keypoints';
import type { GestureResult, GestureStats, GestureConfig } from '@/lib/types';

export function useGestureRecognition() {
  // Dual model state
  const [modelNavigation, setModelNavigation] = useState<tf.LayersModel | null>(null);
  const [modelZoomed, setModelZoomed] = useState<tf.LayersModel | null>(null);
  const [isNavigationLoaded, setIsNavigationLoaded] = useState(false);
  const [isZoomedLoaded, setIsZoomedLoaded] = useState(false);
  const [activeModelType, setActiveModelType] = useState<ModelType>(ModelType.NAVIGATION);
  const [gestureStats, setGestureStats] = useState<GestureStats>({});
  const [totalDetections, setTotalDetections] = useState(0);

  // Computed property for backward compatibility
  const isModelLoaded = isNavigationLoaded && isZoomedLoaded;

  const sequenceRef = useRef<number[][]>([]);
  const predictionsRef = useRef<number[]>([]);
  const lastGestureRef = useRef<string | null>(null);
  const cooldownCounterRef = useRef(0);

  const loadModel = useCallback(async () => {
    try {
      console.log('Loading dual gesture recognition models...');

      // Load navigation model
      console.log('  [1/2] Loading navigation model from /models/navigation/model.json');
      const navModel = await tf.loadLayersModel('/models/navigation/model.json');
      setModelNavigation(navModel);
      setIsNavigationLoaded(true);
      console.log('  ✓ Navigation model loaded (5 gestures)');

      // Load zoomed model
      console.log('  [2/2] Loading zoomed model from /models/zoomed/model.json');
      const zoomedModel = await tf.loadLayersModel('/models/zoomed/model.json');
      setModelZoomed(zoomedModel);
      setIsZoomedLoaded(true);
      console.log('  ✓ Zoomed model loaded (3 gestures)');

      console.log('✓ Both models loaded successfully - dual-model system active');

      // Initialize stats with all possible gestures
      const initialStats: GestureStats = {};
      GESTURES.forEach((g) => {
        initialStats[g.name] = 0;
      });
      setGestureStats(initialStats);
    } catch (error) {
      console.error('Error loading models:', error);
      throw new Error('Failed to load gesture recognition models');
    }
  }, []);

  // Select appropriate model based on zoom state
  const selectModel = useCallback(
    (scale: number): {
      model: tf.LayersModel | null;
      gestures: GestureConfig[];
      modelType: ModelType;
      motionThreshold: number;
    } => {
      if (scale > CONFIG.ZOOM_THRESHOLD) {
        return {
          model: modelZoomed,
          gestures: GESTURES_ZOOMED,
          modelType: ModelType.ZOOMED,
          motionThreshold: CONFIG.MOTION_THRESHOLD_ZOOMED,
        };
      } else {
        return {
          model: modelNavigation,
          gestures: GESTURES_NAVIGATION,
          modelType: ModelType.NAVIGATION,
          motionThreshold: CONFIG.MOTION_THRESHOLD_NAVIGATION,
        };
      }
    },
    [modelNavigation, modelZoomed]
  );

  const processFrame = useCallback(
    (keypoints: number[], scale: number = 1.0): GestureResult | null => {
      // Select appropriate model based on scale
      const { model, gestures, modelType, motionThreshold } = selectModel(scale);

      if (!model || keypoints.length !== CONFIG.NUM_FEATURES) {
        return null;
      }

      // Track model switches and clear sequence buffer on switch
      if (modelType !== activeModelType) {
        console.log(
          `Switching to ${modelType} model (scale: ${scale.toFixed(2)}, motion threshold: ${motionThreshold})`
        );
        setActiveModelType(modelType);
        sequenceRef.current = [];
        predictionsRef.current = [];
      }

      // Add keypoints to sequence
      sequenceRef.current.push(keypoints);
      if (sequenceRef.current.length > CONFIG.SEQUENCE_LENGTH) {
        sequenceRef.current.shift();
      }

      // Decrease cooldown counter
      if (cooldownCounterRef.current > 0) {
        cooldownCounterRef.current--;
      }

      // Need full sequence
      if (sequenceRef.current.length < CONFIG.SEQUENCE_LENGTH) {
        return null;
      }

      // Calculate motion
      const motionInfo = calculateMotion(sequenceRef.current);

      // If not enough motion, return 'none' (use model-specific threshold)
      if (motionInfo.total < motionThreshold) {
        return {
          gesture: 'none',
          confidence: 0,
          isNew: false,
          motionInfo,
        };
      }

      // Make prediction using layers model predict()
      const inputTensor = tf.tensor3d([sequenceRef.current], [
        1,
        CONFIG.SEQUENCE_LENGTH,
        CONFIG.NUM_FEATURES,
      ]);

      // Layers model uses simple predict()
      const prediction = model.predict(inputTensor) as tf.Tensor;
      const predictionData = prediction.dataSync();

      inputTensor.dispose();
      prediction.dispose();

      const predictedClass = predictionData.indexOf(Math.max(...Array.from(predictionData)));
      const confidence = predictionData[predictedClass];
      const predictedGesture = gestures[predictedClass].name;

      // Validate gesture motion
      const motionValid = validateGestureMotion(
        predictedGesture,
        motionInfo,
        CONFIG.MIN_DIRECTIONAL_MOTION
      );

      if (!motionValid) {
        return {
          gesture: 'none',
          confidence: 0,
          isNew: false,
          motionInfo,
        };
      }

      // Add to predictions history
      predictionsRef.current.push(predictedClass);
      if (predictionsRef.current.length > CONFIG.SMOOTHING_WINDOW) {
        predictionsRef.current.shift();
      }

      // Not enough predictions yet
      if (predictionsRef.current.length < CONFIG.SMOOTHING_WINDOW) {
        return null;
      }

      // Get most common prediction (smoothing)
      const counts = predictionsRef.current.reduce(
        (acc, val) => {
          acc[val] = (acc[val] || 0) + 1;
          return acc;
        },
        {} as Record<number, number>
      );

      const mostCommon = Number(
        Object.keys(counts).reduce((a, b) => (counts[Number(a)] > counts[Number(b)] ? a : b))
      );
      let gestureName = gestures[mostCommon].name;

      // Swap swipe directions because video is mirrored (do this AFTER smoothing)
      if (gestureName === 'swipe_left') {
        gestureName = 'swipe_right';
      } else if (gestureName === 'swipe_right') {
        gestureName = 'swipe_left';
      }

      // Check if this is a new detection
      let isNew = false;

      if (confidence > CONFIG.CONFIDENCE_THRESHOLD && cooldownCounterRef.current === 0) {
        if (gestureName !== 'none' && gestureName !== lastGestureRef.current) {
          isNew = true;
          lastGestureRef.current = gestureName;
          cooldownCounterRef.current = CONFIG.GESTURE_COOLDOWN;

          // Update stats
          setGestureStats((prev) => ({
            ...prev,
            [gestureName]: (prev[gestureName] || 0) + 1,
          }));
          setTotalDetections((prev) => prev + 1);
        }
      }

      return {
        gesture: gestureName,
        confidence,
        isNew,
        motionInfo,
      };
    },
    [selectModel, activeModelType]
  );

  const reset = useCallback(() => {
    sequenceRef.current = [];
    predictionsRef.current = [];
    lastGestureRef.current = null;
    cooldownCounterRef.current = 0;

    const initialStats: GestureStats = {};
    GESTURES.forEach((g) => {
      initialStats[g.name] = 0;
    });
    setGestureStats(initialStats);
    setTotalDetections(0);
  }, []);

  return {
    loadModel,
    processFrame,
    reset,
    isModelLoaded,
    gestureStats,
    totalDetections,
  };
}
