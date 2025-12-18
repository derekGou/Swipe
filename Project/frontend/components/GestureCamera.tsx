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

interface GestureCameraProps {
  onGesture?: (gesture: string) => void;
  currentScale?: number;
}

export default function GestureCamera({ onGesture, currentScale = 1.0 }: GestureCameraProps) {
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [handLandmarker, setHandLandmarker] = useState<HandLandmarker | null>(null);
  const [poseLandmarker, setPoseLandmarker] = useState<PoseLandmarker | null>(null);
  const [isInitialized, setIsInitialized] = useState(false);
  const [currentResult, setCurrentResult] = useState<GestureResult | null>(null);
  const [confidenceThreshold] = useState(CONFIG.CONFIDENCE_THRESHOLD);
  const motionThreshold = currentScale > CONFIG.ZOOM_THRESHOLD
    ? CONFIG.MOTION_THRESHOLD_ZOOMED
    : CONFIG.MOTION_THRESHOLD_NAVIGATION;
  const [initStatus, setInitStatus] = useState<string>('Initializing...');
  const [isInFrame, setIsInFrame] = useState<boolean>(true);
  const lastActionGestureRef = useRef<string | null>(null);
  const labelTimeoutRef = useRef<NodeJS.Timeout | null>(null);

  const animationFrameRef = useRef<number | null>(null);

  const { loadModel, processFrame, isModelLoaded } = useGestureRecognition();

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
    const video = videoRef.current;

    const startCamera = async () => {
      if (!video) return;

      try {
        setInitStatus('Starting camera...');
        const stream = await navigator.mediaDevices.getUserMedia({
          video: { width: 1280, height: 720, facingMode: 'user' },
        });
        video.srcObject = stream;
        await video.play();
        setIsInitialized(true);
        setInitStatus('Camera ready');
        console.log('Camera started');
      } catch (error) {
        // Ignore AbortError as it's harmless (happens during initialization)
        if (error instanceof Error && error.name !== 'AbortError') {
          console.error('Error accessing camera:', error);
          setInitStatus(`Camera error: ${error.message}`);
        }
      }
    };

    startCamera();

    return () => {
      if (video?.srcObject) {
        const tracks = (video.srcObject as MediaStream).getTracks();
        tracks.forEach((track) => track.stop());
      }
      if (labelTimeoutRef.current) {
        clearTimeout(labelTimeoutRef.current);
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

      // Check if user is in frame (either pose or hands detected)
      const userDetected =
        (poseResults.landmarks && poseResults.landmarks.length > 0) ||
        (handResults.landmarks && handResults.landmarks.length > 0);
      setIsInFrame(userDetected);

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

      // Process frame with layers model (pass current scale for model selection)
      const gestureResult = processFrame(keypoints, currentScale);
      if (gestureResult) {
        if (gestureResult.isNew) {
          console.log(
            `Detected: ${gestureResult.gesture.toUpperCase()} (confidence: ${gestureResult.confidence.toFixed(3)}, motion: ${gestureResult.motionInfo.total.toFixed(3)})`
          );

          // Update current result and track the last action gesture
          setCurrentResult(gestureResult);
          lastActionGestureRef.current = gestureResult.gesture;

          // Clear any existing timeout
          if (labelTimeoutRef.current) {
            clearTimeout(labelTimeoutRef.current);
          }

          // Set timeout to hide label after 1.5 seconds
          labelTimeoutRef.current = setTimeout(() => {
            setCurrentResult(null);
          }, 1500);

          // Trigger callback for gesture actions
          if (onGesture && gestureResult.gesture !== 'none') {
            onGesture(gestureResult.gesture);
          }
        }
      }

      animationFrameRef.current = requestAnimationFrame(processVideoFrame);
    },
    [handLandmarker, poseLandmarker, isModelLoaded, processFrame, onGesture, currentScale]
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

  return (
    <div
      className="w-full h-full relative bg-gray-900 rounded-xl overflow-hidden transition-all duration-300"
      style={{
        border: `6px solid ${isInFrame ? '#3b82f6' : '#ef4444'}`,
        boxShadow: `0 0 20px ${isInFrame ? '#3b82f680' : '#ef444480'}`,
      }}
    >
      <video ref={videoRef} className="hidden" playsInline style={{ transform: 'scaleX(-1)' }} />
      <canvas ref={canvasRef} className="w-full h-full object-contain" />

      {/* Current Gesture Overlay */}
      {currentResult &&
        currentResult.confidence > confidenceThreshold &&
        currentResult.motionInfo.total >= motionThreshold && (
          <div className="absolute top-4 left-4 bg-black/70 backdrop-blur-md rounded-lg p-4 min-w-[200px]">
            <div
              className="text-2xl font-bold mb-2"
              style={{ color: getGestureColor(currentResult.gesture) }}
            >
              {currentResult.gesture.toUpperCase()}
            </div>

            <div className="mb-2">
              <div className="flex justify-between text-xs text-gray-300 mb-1">
                <span>Confidence</span>
                <span>{currentResult.confidence.toFixed(2)}</span>
              </div>
              <div className="w-full h-4 bg-gray-700 rounded-full overflow-hidden">
                <div
                  className="h-full transition-all duration-300"
                  style={{
                    width: `${currentResult.confidence * 100}%`,
                    backgroundColor: getGestureColor(currentResult.gesture),
                  }}
                />
              </div>
            </div>

            <div className="text-xs text-gray-300">
              <div>Motion: {currentResult.motionInfo.total.toFixed(2)}</div>
            </div>

            {currentResult.isNew && (
              <div className="absolute top-2 right-2 w-4 h-4 bg-green-500 rounded-full animate-ping" />
            )}
          </div>
        )}

      {!currentResult && (
        <div className="absolute top-4 left-4 bg-black/50 backdrop-blur-md rounded-lg p-3">
          <div className="text-gray-300 text-sm">
            {isModelLoaded && handLandmarker && poseLandmarker && isInitialized
              ? 'Waiting for gesture...'
              : initStatus}
          </div>
        </div>
      )}

      {/* Frame Detection Status */}
      <div className="absolute bottom-4 right-4 bg-black/70 backdrop-blur-md rounded-lg p-3">
        <div className="flex items-center gap-2">
          <div
            className={`w-3 h-3 rounded-full transition-colors duration-300 ${
              isInFrame ? 'bg-blue-500' : 'bg-red-500'
            }`}
          />
          <div className="text-sm text-gray-300">
            {isInFrame ? 'In Frame' : 'Out of Frame'}
          </div>
        </div>
      </div>
    </div>
  );
}
