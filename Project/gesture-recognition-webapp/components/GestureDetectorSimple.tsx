'use client';

import { useRef, useEffect, useState, useCallback } from 'react';
import {
  HandLandmarker,
  PoseLandmarker,
  FilesetResolver,
  DrawingUtils,
} from '@mediapipe/tasks-vision';
import { useGestureRecognition } from '@/hooks/useGestureRecognition';
import { extractKeypointsArmsOnly } from '@/lib/keypoints';
import { GESTURES, CONFIG } from '@/lib/types';
import type { GestureResult } from '@/lib/types';

export default function GestureDetectorSimple() {
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [handLandmarker, setHandLandmarker] = useState<HandLandmarker | null>(null);
  const [poseLandmarker, setPoseLandmarker] = useState<PoseLandmarker | null>(null);
  const [isInitialized, setIsInitialized] = useState(false);
  const [fps, setFps] = useState(0);
  const [currentResult, setCurrentResult] = useState<GestureResult | null>(null);
  const [confidenceThreshold, setConfidenceThreshold] = useState(CONFIG.CONFIDENCE_THRESHOLD);
  const [motionThreshold, setMotionThreshold] = useState(CONFIG.MOTION_THRESHOLD);
  const [initStatus, setInitStatus] = useState<string>('Initializing...');

  const animationFrameRef = useRef<number | null>(null);
  const lastTimeRef = useRef<number>(0);
  const fpsCounterRef = useRef<number[]>([]);

  const { loadModel, processFrame, reset, isModelLoaded, gestureStats, totalDetections } =
    useGestureRecognition();

  useEffect(() => {
    const initializeMediaPipe = async () => {
      try {
        setInitStatus('Loading MediaPipe...');
        console.log('Initializing MediaPipe...');

        const vision = await FilesetResolver.forVisionTasks(
          'https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/wasm'
        );

        setInitStatus('Loading Hand Landmarker...');
        console.log('Creating HandLandmarker...');
        const hands = await HandLandmarker.createFromOptions(vision, {
          baseOptions: {
            modelAssetPath:
              'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task',
            delegate: 'GPU',
          },
          runningMode: 'VIDEO',
          numHands: 2,
          minHandDetectionConfidence: 0.5,
          minHandPresenceConfidence: 0.5,
          minTrackingConfidence: 0.5,
        });
        setHandLandmarker(hands);
        console.log('Hand landmarker initialized');

        setInitStatus('Loading Pose Landmarker...');
        console.log('Creating PoseLandmarker...');
        const pose = await PoseLandmarker.createFromOptions(vision, {
          baseOptions: {
            modelAssetPath:
              'https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task',
            delegate: 'GPU',
          },
          runningMode: 'VIDEO',
          minPoseDetectionConfidence: 0.5,
          minPosePresenceConfidence: 0.5,
          minTrackingConfidence: 0.5,
        });
        setPoseLandmarker(pose);
        console.log('Pose landmarker initialized');

        setInitStatus('MediaPipe Ready');
        console.log('All MediaPipe components initialized successfully');
      } catch (error) {
        console.error('Error initializing MediaPipe:', error);
        setInitStatus(`Error: ${error instanceof Error ? error.message : 'Unknown error'}`);
      }
    };

    initializeMediaPipe();
    loadModel();
  }, [loadModel]);

  useEffect(() => {
    const startCamera = async () => {
      if (!videoRef.current) return;

      try {
        setInitStatus('Starting camera...');
        const stream = await navigator.mediaDevices.getUserMedia({
          video: { width: 1280, height: 720, facingMode: 'user' },
        });
        videoRef.current.srcObject = stream;
        await videoRef.current.play();
        setIsInitialized(true);
        setInitStatus('Camera ready');
        console.log('Camera started');
      } catch (error) {
        console.error('Error accessing camera:', error);
        setInitStatus(`Camera error: ${error instanceof Error ? error.message : 'Unknown error'}`);
      }
    };

    startCamera();

    return () => {
      if (videoRef.current?.srcObject) {
        const tracks = (videoRef.current.srcObject as MediaStream).getTracks();
        tracks.forEach((track) => track.stop());
      }
    };
  }, []);

  const processVideoFrame = useCallback(
    (timestamp: number) => {
      if (
        !videoRef.current ||
        !canvasRef.current ||
        !handLandmarker ||
        !poseLandmarker ||
        !isModelLoaded ||
        videoRef.current.readyState !== 4
      ) {
        animationFrameRef.current = requestAnimationFrame(processVideoFrame);
        return;
      }

      const canvas = canvasRef.current;
      const ctx = canvas.getContext('2d');
      if (!ctx) return;

      // Calculate FPS
      const deltaTime = timestamp - lastTimeRef.current;
      if (deltaTime > 0) {
        const currentFps = 1000 / deltaTime;
        fpsCounterRef.current.push(currentFps);
        if (fpsCounterRef.current.length > 30) {
          fpsCounterRef.current.shift();
        }
        const avgFps =
          fpsCounterRef.current.reduce((a, b) => a + b, 0) / fpsCounterRef.current.length;
        setFps(avgFps);
      }
      lastTimeRef.current = timestamp;

      // Set canvas size
      canvas.width = videoRef.current.videoWidth;
      canvas.height = videoRef.current.videoHeight;

      // Draw video frame MIRRORED (like a selfie camera)
      ctx.save();
      ctx.scale(-1, 1);
      ctx.translate(-canvas.width, 0);
      ctx.drawImage(videoRef.current, 0, 0, canvas.width, canvas.height);
      ctx.restore();

      // Process with MediaPipe
      const handResults = handLandmarker.detectForVideo(videoRef.current, timestamp);
      const poseResults = poseLandmarker.detectForVideo(videoRef.current, timestamp);

      // Draw landmarks
      const drawingUtils = new DrawingUtils(ctx);

      // Draw pose landmarks
      if (poseResults.landmarks && poseResults.landmarks.length > 0) {
        for (const landmarks of poseResults.landmarks) {
          drawingUtils.drawLandmarks(landmarks, {
            radius: 2,
            color: '#00FF00',
          });
          drawingUtils.drawConnectors(landmarks, PoseLandmarker.POSE_CONNECTIONS, {
            color: '#00FF00',
            lineWidth: 2,
          });
        }
      }

      // Draw hand landmarks
      if (handResults.landmarks && handResults.landmarks.length > 0) {
        for (const landmarks of handResults.landmarks) {
          drawingUtils.drawLandmarks(landmarks, {
            radius: 3,
            color: '#FF0000',
          });
          drawingUtils.drawConnectors(landmarks, HandLandmarker.HAND_CONNECTIONS, {
            color: '#FF0000',
            lineWidth: 2,
          });
        }
      }

      // Extract keypoints
      const poseLandmarks = poseResults.landmarks?.[0];
      const leftHand =
        handResults.landmarks && handResults.handedness
          ? handResults.landmarks[
              handResults.handedness.findIndex((h) => h[0]?.categoryName === 'Left')
            ]
          : undefined;
      const rightHand =
        handResults.landmarks && handResults.handedness
          ? handResults.landmarks[
              handResults.handedness.findIndex((h) => h[0]?.categoryName === 'Right')
            ]
          : undefined;

      const keypoints = extractKeypointsArmsOnly(poseLandmarks, leftHand, rightHand);

      // Process frame with layers model
      const gestureResult = processFrame(keypoints);
      if (gestureResult) {
        setCurrentResult(gestureResult);

        if (gestureResult.isNew) {
          console.log(
            `Detected: ${gestureResult.gesture.toUpperCase()} (confidence: ${gestureResult.confidence.toFixed(3)}, motion: ${gestureResult.motionInfo.total.toFixed(3)})`
          );
        }
      }

      animationFrameRef.current = requestAnimationFrame(processVideoFrame);
    },
    [handLandmarker, poseLandmarker, isModelLoaded, processFrame]
  );

  useEffect(() => {
    if (isInitialized && handLandmarker && poseLandmarker && isModelLoaded) {
      animationFrameRef.current = requestAnimationFrame(processVideoFrame);
    }

    return () => {
      if (animationFrameRef.current) {
        cancelAnimationFrame(animationFrameRef.current);
      }
    };
  }, [isInitialized, handLandmarker, poseLandmarker, isModelLoaded, processVideoFrame]);

  const getGestureColor = (gestureName: string) => {
    const gesture = GESTURES.find((g) => g.name === gestureName);
    return gesture?.color || '#FFFFFF';
  };

  const handleReset = () => {
    reset();
    setCurrentResult(null);
  };

  return (
    <div className="w-full h-screen bg-gray-900 flex flex-col">
      <div className="flex-1 relative">
        <video ref={videoRef} className="hidden" playsInline style={{ transform: 'scaleX(-1)' }} />
        <canvas ref={canvasRef} className="w-full h-full object-contain" />

        {/* Current Gesture Overlay */}
        {currentResult &&
          currentResult.confidence > confidenceThreshold &&
          currentResult.motionInfo.total >= motionThreshold && (
            <div className="absolute top-4 left-4 bg-black/70 backdrop-blur-md rounded-lg p-6 min-w-[320px]">
              <div
                className="text-3xl font-bold mb-3"
                style={{ color: getGestureColor(currentResult.gesture) }}
              >
                {currentResult.gesture.toUpperCase()}
              </div>

              <div className="mb-3">
                <div className="flex justify-between text-sm text-gray-300 mb-1">
                  <span>Confidence</span>
                  <span>{currentResult.confidence.toFixed(2)}</span>
                </div>
                <div className="w-full h-6 bg-gray-700 rounded-full overflow-hidden">
                  <div
                    className="h-full transition-all duration-300"
                    style={{
                      width: `${currentResult.confidence * 100}%`,
                      backgroundColor: getGestureColor(currentResult.gesture),
                    }}
                  />
                </div>
              </div>

              <div className="text-sm text-gray-300">
                <div>Motion: {currentResult.motionInfo.total.toFixed(2)}</div>
                <div className="text-xs text-gray-400">
                  H: {currentResult.motionInfo.horizontal.toFixed(1)} V:{' '}
                  {currentResult.motionInfo.vertical.toFixed(1)}
                </div>
              </div>

              {currentResult.isNew && (
                <div className="absolute top-4 right-4 w-6 h-6 bg-green-500 rounded-full animate-ping" />
              )}
            </div>
          )}

        {!currentResult && (
          <div className="absolute top-4 left-4 bg-black/50 backdrop-blur-md rounded-lg p-4">
            <div className="text-gray-300 text-sm">
              {isModelLoaded && handLandmarker && poseLandmarker && isInitialized
                ? 'Waiting for gesture...'
                : initStatus}
            </div>
          </div>
        )}
      </div>

      {/* Bottom Stats Panel */}
      <div className="bg-black/90 border-t border-gray-700 p-4">
        <div className="max-w-7xl mx-auto">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-6 text-sm text-gray-300">
              <div>FPS: {fps.toFixed(1)}</div>
              <div>Detections: {totalDetections}</div>
              <div>
                Conf: {confidenceThreshold.toFixed(2)} | Motion: {motionThreshold.toFixed(2)}
              </div>
            </div>

            <div className="flex gap-2">
              <button
                onClick={() => setConfidenceThreshold((prev) => Math.max(0, prev - 0.05))}
                className="px-3 py-1 bg-gray-700 hover:bg-gray-600 rounded text-sm text-white"
              >
                - Conf
              </button>
              <button
                onClick={() => setConfidenceThreshold((prev) => Math.min(1, prev + 0.05))}
                className="px-3 py-1 bg-gray-700 hover:bg-gray-600 rounded text-sm text-white"
              >
                + Conf
              </button>
              <button
                onClick={() => setMotionThreshold((prev) => Math.max(0, prev - 0.1))}
                className="px-3 py-1 bg-gray-700 hover:bg-gray-600 rounded text-sm text-white"
              >
                - Motion
              </button>
              <button
                onClick={() => setMotionThreshold((prev) => Math.min(10, prev + 0.1))}
                className="px-3 py-1 bg-gray-700 hover:bg-gray-600 rounded text-sm text-white"
              >
                + Motion
              </button>
              <button
                onClick={handleReset}
                className="px-4 py-1 bg-blue-600 hover:bg-blue-500 rounded text-sm text-white"
              >
                Reset
              </button>
            </div>
          </div>

          {/* Gesture Counts */}
          <div className="grid grid-cols-5 gap-3">
            {GESTURES.filter((g) => g.name !== 'none').map((gesture) => (
              <div
                key={gesture.name}
                className="bg-gray-800 rounded p-3 flex items-center justify-between"
              >
                <div>
                  <div className="text-xs text-gray-400">{gesture.name}</div>
                  <div className="text-lg font-bold" style={{ color: gesture.color }}>
                    {gestureStats[gesture.name] || 0}
                  </div>
                </div>
              </div>
            ))}
          </div>

          {/* Loading Status */}
          {(!isInitialized || !isModelLoaded || !handLandmarker || !poseLandmarker) && (
            <div className="mt-4 text-center text-yellow-400 text-sm">{initStatus}</div>
          )}
        </div>
      </div>
    </div>
  );
}
