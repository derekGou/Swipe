export interface GestureConfig {
  name: string;
  color: string;
  description: string;
}

export interface MotionInfo {
  total: number;
  horizontal: number;
  vertical: number;
}

export interface GestureResult {
  gesture: string;
  confidence: number;
  isNew: boolean;
  motionInfo: MotionInfo;
}

export interface GestureStats {
  [key: string]: number;
}

export const GESTURES: GestureConfig[] = [
  { name: 'swipe_left', color: '#FF6B6B', description: 'Swipe hand right to left' },
  { name: 'swipe_right', color: '#4ECDC4', description: 'Swipe hand left to right' },
  { name: 'zoom', color: '#45B7D1', description: 'Pinch or spread hands' },
  { name: 'pan', color: '#96CEB4', description: 'Open palm, move around' },
  { name: 'sixseven', color: '#FFEAA7', description: 'Up/down gesture' },
  { name: 'none', color: '#DFE6E9', description: 'No gesture' },
];

export const CONFIG = {
  SEQUENCE_LENGTH: 15,
  NUM_FEATURES: 144,
  NUM_CLASSES: 6,
  CONFIDENCE_THRESHOLD: 0.4,
  SMOOTHING_WINDOW: 5,
  GESTURE_COOLDOWN: 10,
  MOTION_THRESHOLD: 3.5,
  MIN_DIRECTIONAL_MOTION: 0.3,
};
