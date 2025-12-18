import { NormalizedLandmark } from '@mediapipe/tasks-vision';

const ARM_POSE_INDICES = [11, 12, 13, 14, 15, 16];

export function extractKeypointsArmsOnly(
  poseLandmarks: NormalizedLandmark[] | undefined,
  leftHandLandmarks: NormalizedLandmark[] | undefined,
  rightHandLandmarks: NormalizedLandmark[] | undefined
): number[] {
  const keypoints: number[] = [];

  // Extract arm pose landmarks (6 points * 3 coords = 18 features)
  // IMPORTANT: Using visibility instead of z to match Python training data
  if (poseLandmarks && poseLandmarks.length > 0) {
    for (const idx of ARM_POSE_INDICES) {
      if (idx < poseLandmarks.length) {
        const landmark = poseLandmarks[idx];
        keypoints.push(landmark.x, landmark.y, landmark.visibility || 0);
      } else {
        keypoints.push(0, 0, 0);
      }
    }
  } else {
    // No pose detected, fill with zeros
    for (let i = 0; i < 18; i++) {
      keypoints.push(0);
    }
  }

  // Extract left hand landmarks (21 points * 3 coords = 63 features)
  if (leftHandLandmarks && leftHandLandmarks.length === 21) {
    for (const landmark of leftHandLandmarks) {
      keypoints.push(landmark.x, landmark.y, landmark.z);
    }
  } else {
    // No left hand detected, fill with zeros
    for (let i = 0; i < 63; i++) {
      keypoints.push(0);
    }
  }

  // Extract right hand landmarks (21 points * 3 coords = 63 features)
  if (rightHandLandmarks && rightHandLandmarks.length === 21) {
    for (const landmark of rightHandLandmarks) {
      keypoints.push(landmark.x, landmark.y, landmark.z);
    }
  } else {
    // No right hand detected, fill with zeros
    for (let i = 0; i < 63; i++) {
      keypoints.push(0);
    }
  }

  // Total: 18 + 63 + 63 = 144 features
  return keypoints;
}

export function calculateMotion(sequence: number[][]): {
  total: number;
  horizontal: number;
  vertical: number;
} {
  if (sequence.length < 2) {
    return { total: 0, horizontal: 0, vertical: 0 };
  }

  let totalMotion = 0;
  let horizontalMotion = 0;
  let verticalMotion = 0;

  for (let i = 1; i < sequence.length; i++) {
    const prev = sequence[i - 1];
    const curr = sequence[i];

    // Hand keypoints are the last 126 values (21 points * 3 coords * 2 hands)
    const handStartIdx = 18; // After arm keypoints

    for (let j = handStartIdx; j < prev.length; j += 3) {
      const dx = Math.abs(curr[j] - prev[j]); // X movement
      const dy = Math.abs(curr[j + 1] - prev[j + 1]); // Y movement
      const dz = Math.abs(curr[j + 2] - prev[j + 2]); // Z movement

      horizontalMotion += dx;
      verticalMotion += dy;
      totalMotion += dx + dy + dz;
    }
  }

  return {
    total: totalMotion,
    horizontal: horizontalMotion,
    vertical: verticalMotion,
  };
}

export function validateGestureMotion(
  gesture: string,
  motionInfo: { horizontal: number; vertical: number },
  minDirectional: number = 0.3
): boolean {
  const { horizontal, vertical } = motionInfo;

  switch (gesture) {
    case 'swipe_left':
    case 'swipe_right':
      return horizontal > minDirectional;
    case 'sixseven':
      return vertical > minDirectional;
    case 'zoom':
    case 'pan':
      return horizontal + vertical > minDirectional;
    case 'none':
      return true;
    default:
      return true;
  }
}
