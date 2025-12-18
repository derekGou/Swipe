import { describe, it, expect } from 'vitest';
import {
  extractKeypointsArmsOnly,
  calculateMotion,
  validateGestureMotion,
} from '@/lib/keypoints';
import type { NormalizedLandmark } from '@mediapipe/tasks-vision';

describe('extractKeypointsArmsOnly', () => {
  it('should extract exactly 144 features from complete landmarks', () => {
    // ARRANGE: Create mock landmarks with all data
    const poseLandmarks: NormalizedLandmark[] = Array.from({ length: 33 }, (_, i) => ({
      x: i * 0.01,
      y: i * 0.01,
      z: i * 0.01,
      visibility: 0.9,
    }));

    const leftHandLandmarks: NormalizedLandmark[] = Array.from({ length: 21 }, (_, i) => ({
      x: i * 0.02,
      y: i * 0.02,
      z: i * 0.02,
    }));

    const rightHandLandmarks: NormalizedLandmark[] = Array.from({ length: 21 }, (_, i) => ({
      x: i * 0.03,
      y: i * 0.03,
      z: i * 0.03,
    }));

    // ACT: Extract keypoints
    const keypoints = extractKeypointsArmsOnly(
      poseLandmarks,
      leftHandLandmarks,
      rightHandLandmarks
    );

    // ASSERT: Should have exactly 144 features
    // 6 arm points * 3 coords = 18
    // 21 left hand * 3 = 63
    // 21 right hand * 3 = 63
    // Total: 144
    expect(keypoints).toHaveLength(144);
    expect(Array.isArray(keypoints)).toBe(true);
  });

  it('should use visibility for pose landmarks, not z coordinate', () => {
    // ARRANGE: Create pose landmarks with high z but specific visibility
    const poseLandmarks: NormalizedLandmark[] = Array.from({ length: 33 }, (_, i) => ({
      x: 0.5,
      y: 0.5,
      z: 999.0, // Should NOT be used
      visibility: 0.85, // Should be used instead
    }));

    // ACT: Extract keypoints
    const keypoints = extractKeypointsArmsOnly(poseLandmarks, undefined, undefined);

    // ASSERT: Every third value in first 18 should be 0.85 (visibility), not 999
    // ARM_POSE_INDICES = [11, 12, 13, 14, 15, 16], so 6 points
    for (let i = 2; i < 18; i += 3) {
      expect(keypoints[i]).toBe(0.85); // visibility value
      expect(keypoints[i]).not.toBe(999.0); // not z value
    }
  });

  it('should fill zeros when pose landmarks are missing', () => {
    // ARRANGE: Only provide hand landmarks
    const handLandmarks: NormalizedLandmark[] = Array.from({ length: 21 }, () => ({
      x: 0.5,
      y: 0.5,
      z: 0.5,
    }));

    // ACT: Extract keypoints
    const keypoints = extractKeypointsArmsOnly(undefined, handLandmarks, handLandmarks);

    // ASSERT: First 18 values (pose) should be zeros
    const poseKeypoints = keypoints.slice(0, 18);
    expect(poseKeypoints).toEqual(new Array(18).fill(0));
  });

  it('should fill zeros when pose landmarks array is empty', () => {
    // ARRANGE: Empty pose landmarks array
    const emptyPose: NormalizedLandmark[] = [];
    const handLandmarks: NormalizedLandmark[] = Array.from({ length: 21 }, () => ({
      x: 0.5,
      y: 0.5,
      z: 0.5,
    }));

    // ACT: Extract keypoints
    const keypoints = extractKeypointsArmsOnly(emptyPose, handLandmarks, handLandmarks);

    // ASSERT: First 18 values should be zeros
    expect(keypoints.slice(0, 18)).toEqual(new Array(18).fill(0));
  });

  it('should fill zeros when left hand landmarks are missing', () => {
    // ARRANGE: Pose and right hand only
    const poseLandmarks: NormalizedLandmark[] = Array.from({ length: 33 }, (_, i) => ({
      x: i * 0.01,
      y: i * 0.01,
      z: i * 0.01,
      visibility: 0.9,
    }));

    const rightHandLandmarks: NormalizedLandmark[] = Array.from({ length: 21 }, () => ({
      x: 0.5,
      y: 0.5,
      z: 0.5,
    }));

    // ACT: Extract keypoints
    const keypoints = extractKeypointsArmsOnly(poseLandmarks, undefined, rightHandLandmarks);

    // ASSERT: Left hand keypoints (indices 18-80) should be zeros
    const leftHandKeypoints = keypoints.slice(18, 81);
    expect(leftHandKeypoints).toEqual(new Array(63).fill(0));
  });

  it('should fill zeros when right hand landmarks are missing', () => {
    // ARRANGE: Pose and left hand only
    const poseLandmarks: NormalizedLandmark[] = Array.from({ length: 33 }, (_, i) => ({
      x: i * 0.01,
      y: i * 0.01,
      z: i * 0.01,
      visibility: 0.9,
    }));

    const leftHandLandmarks: NormalizedLandmark[] = Array.from({ length: 21 }, () => ({
      x: 0.5,
      y: 0.5,
      z: 0.5,
    }));

    // ACT: Extract keypoints
    const keypoints = extractKeypointsArmsOnly(poseLandmarks, leftHandLandmarks, undefined);

    // ASSERT: Right hand keypoints (indices 81-143) should be zeros
    const rightHandKeypoints = keypoints.slice(81, 144);
    expect(rightHandKeypoints).toEqual(new Array(63).fill(0));
  });

  it('should fill zeros when hand landmarks have wrong length', () => {
    // ARRANGE: Hand landmarks with incorrect length (not 21)
    const poseLandmarks: NormalizedLandmark[] = Array.from({ length: 33 }, (_, i) => ({
      x: i * 0.01,
      y: i * 0.01,
      z: i * 0.01,
      visibility: 0.9,
    }));

    const invalidHand: NormalizedLandmark[] = Array.from({ length: 10 }, () => ({
      x: 0.5,
      y: 0.5,
      z: 0.5,
    }));

    // ACT: Extract keypoints
    const keypoints = extractKeypointsArmsOnly(poseLandmarks, invalidHand, invalidHand);

    // ASSERT: Both hand sections should be zeros
    expect(keypoints.slice(18, 81)).toEqual(new Array(63).fill(0));
    expect(keypoints.slice(81, 144)).toEqual(new Array(63).fill(0));
  });

  it('should handle case when pose landmarks are shorter than expected indices', () => {
    // ARRANGE: Pose with only 12 landmarks (missing indices 13-16)
    const shortPose: NormalizedLandmark[] = Array.from({ length: 12 }, (_, i) => ({
      x: i * 0.01,
      y: i * 0.01,
      z: i * 0.01,
      visibility: 0.9,
    }));

    // ACT: Extract keypoints
    const keypoints = extractKeypointsArmsOnly(shortPose, undefined, undefined);

    // ASSERT: Should have 144 features total
    expect(keypoints).toHaveLength(144);
    // ARM_POSE_INDICES = [11, 12, 13, 14, 15, 16]
    // Index 11 exists: x, y, visibility
    // Index 12 and beyond don't exist: should be 0, 0, 0
  });

  it('should handle undefined visibility by using 0', () => {
    // ARRANGE: Pose landmarks without visibility field
    const poseWithoutVisibility: NormalizedLandmark[] = Array.from({ length: 33 }, (_, i) => ({
      x: i * 0.01,
      y: i * 0.01,
      z: i * 0.01,
      // visibility not defined
    }));

    // ACT: Extract keypoints
    const keypoints = extractKeypointsArmsOnly(poseWithoutVisibility, undefined, undefined);

    // ASSERT: Visibility values should be 0
    for (let i = 2; i < 18; i += 3) {
      expect(keypoints[i]).toBe(0);
    }
  });

  it('should correctly sequence hand landmarks with x, y, z', () => {
    // ARRANGE: Left hand with specific values
    const leftHand: NormalizedLandmark[] = [
      { x: 0.1, y: 0.2, z: 0.3 },
      { x: 0.4, y: 0.5, z: 0.6 },
      ...Array.from({ length: 19 }, () => ({ x: 0, y: 0, z: 0 })),
    ];

    // ACT: Extract keypoints
    const keypoints = extractKeypointsArmsOnly(undefined, leftHand, undefined);

    // ASSERT: Check first few left hand values
    expect(keypoints[18]).toBe(0.1); // First point x
    expect(keypoints[19]).toBe(0.2); // First point y
    expect(keypoints[20]).toBe(0.3); // First point z
    expect(keypoints[21]).toBe(0.4); // Second point x
    expect(keypoints[22]).toBe(0.5); // Second point y
    expect(keypoints[23]).toBe(0.6); // Second point z
  });
});

describe('calculateMotion', () => {
  it('should return zero motion for single frame', () => {
    // ARRANGE: Sequence with only one frame
    const sequence = [new Array(144).fill(0)];

    // ACT: Calculate motion
    const motion = calculateMotion(sequence);

    // ASSERT: No motion with single frame
    expect(motion.total).toBe(0);
    expect(motion.horizontal).toBe(0);
    expect(motion.vertical).toBe(0);
  });

  it('should return zero motion for empty sequence', () => {
    // ARRANGE: Empty sequence
    const sequence: number[][] = [];

    // ACT: Calculate motion
    const motion = calculateMotion(sequence);

    // ASSERT: No motion
    expect(motion.total).toBe(0);
    expect(motion.horizontal).toBe(0);
    expect(motion.vertical).toBe(0);
  });

  it('should calculate horizontal motion for hand movement', () => {
    // ARRANGE: Two frames with horizontal hand movement
    const frame1 = new Array(144).fill(0);
    const frame2 = [...frame1];

    // Move hand keypoints horizontally (starting at index 18)
    for (let i = 18; i < 144; i += 3) {
      frame2[i] = 0.5; // X coordinate changes by 0.5
    }

    const sequence = [frame1, frame2];

    // ACT: Calculate motion
    const motion = calculateMotion(sequence);

    // ASSERT: Should detect horizontal motion
    expect(motion.horizontal).toBeGreaterThan(0);
    expect(motion.total).toBeGreaterThan(0);
  });

  it('should calculate vertical motion for hand movement', () => {
    // ARRANGE: Two frames with vertical hand movement
    const frame1 = new Array(144).fill(0);
    const frame2 = [...frame1];

    // Move hand keypoints vertically (Y coordinates at indices 19, 22, 25, ...)
    for (let i = 19; i < 144; i += 3) {
      frame2[i] = 0.3; // Y coordinate changes by 0.3
    }

    const sequence = [frame1, frame2];

    // ACT: Calculate motion
    const motion = calculateMotion(sequence);

    // ASSERT: Should detect vertical motion
    expect(motion.vertical).toBeGreaterThan(0);
    expect(motion.total).toBeGreaterThan(0);
  });

  it('should only calculate motion for hand keypoints, not arms', () => {
    // ARRANGE: Two frames with arm movement but no hand movement
    const frame1 = new Array(144).fill(0);
    const frame2 = [...frame1];

    // Move only arm keypoints (indices 0-17) - should NOT affect motion
    for (let i = 0; i < 18; i++) {
      frame2[i] = 1.0;
    }

    const sequence = [frame1, frame2];

    // ACT: Calculate motion
    const motion = calculateMotion(sequence);

    // ASSERT: Motion should be zero (arms ignored)
    expect(motion.total).toBe(0);
    expect(motion.horizontal).toBe(0);
    expect(motion.vertical).toBe(0);
  });

  it('should accumulate motion across multiple frames', () => {
    // ARRANGE: Three frames with progressive movement
    const frame1 = new Array(144).fill(0);
    const frame2 = [...frame1];
    const frame3 = [...frame1];

    // Frame 2: move by 0.1
    for (let i = 18; i < 144; i += 3) {
      frame2[i] = 0.1;
    }

    // Frame 3: move by 0.2 total
    for (let i = 18; i < 144; i += 3) {
      frame3[i] = 0.2;
    }

    const sequence = [frame1, frame2, frame3];

    // ACT: Calculate motion
    const motion = calculateMotion(sequence);

    // ASSERT: Motion should accumulate across all frame transitions
    expect(motion.total).toBeGreaterThan(0);
    // Should be roughly 2x the motion of just 2 frames
    const twoFrameMotion = calculateMotion([frame1, frame2]);
    expect(motion.total).toBeGreaterThan(twoFrameMotion.total);
  });

  it('should calculate total motion as sum of x, y, z movements', () => {
    // ARRANGE: Two frames with known movement
    const frame1 = new Array(144).fill(0);
    const frame2 = [...frame1];

    // Move first hand point by known amounts
    frame2[18] = 0.1; // dx = 0.1
    frame2[19] = 0.2; // dy = 0.2
    frame2[20] = 0.3; // dz = 0.3

    const sequence = [frame1, frame2];

    // ACT: Calculate motion
    const motion = calculateMotion(sequence);

    // ASSERT: Total should include all dimensions
    // For 42 hand points (21 left + 21 right), only first changed
    expect(motion.horizontal).toBeCloseTo(0.1, 5);
    expect(motion.vertical).toBeCloseTo(0.2, 5);
    expect(motion.total).toBeCloseTo(0.6, 5); // 0.1 + 0.2 + 0.3
  });

  it('should use absolute values for motion calculation', () => {
    // ARRANGE: Two frames with negative movement
    const frame1 = new Array(144).fill(0.5);
    const frame2 = [...frame1];

    // Move hand keypoints negatively
    for (let i = 18; i < 144; i += 3) {
      frame2[i] = 0.0; // Movement: 0.5 -> 0.0 (delta = -0.5, abs = 0.5)
    }

    const sequence = [frame1, frame2];

    // ACT: Calculate motion
    const motion = calculateMotion(sequence);

    // ASSERT: Should use absolute values (positive motion)
    expect(motion.horizontal).toBeGreaterThan(0);
    expect(motion.total).toBeGreaterThan(0);
  });
});

describe('validateGestureMotion', () => {
  it('should require horizontal motion for swipe_left', () => {
    // ARRANGE: Motion info with high horizontal, low vertical
    const validMotion = { horizontal: 0.5, vertical: 0.1 };
    const invalidMotion = { horizontal: 0.1, vertical: 0.5 };

    // ACT & ASSERT: Should validate based on horizontal motion
    expect(validateGestureMotion('swipe_left', validMotion, 0.3)).toBe(true);
    expect(validateGestureMotion('swipe_left', invalidMotion, 0.3)).toBe(false);
  });

  it('should require horizontal motion for swipe_right', () => {
    // ARRANGE: Motion info with high horizontal, low vertical
    const validMotion = { horizontal: 0.5, vertical: 0.1 };
    const invalidMotion = { horizontal: 0.2, vertical: 0.5 };

    // ACT & ASSERT: Should validate based on horizontal motion
    expect(validateGestureMotion('swipe_right', validMotion, 0.3)).toBe(true);
    expect(validateGestureMotion('swipe_right', invalidMotion, 0.3)).toBe(false);
  });

  it('should require vertical motion for sixseven', () => {
    // ARRANGE: Motion info with high vertical, low horizontal
    const validMotion = { horizontal: 0.1, vertical: 0.5 };
    const invalidMotion = { horizontal: 0.5, vertical: 0.1 };

    // ACT & ASSERT: Should validate based on vertical motion
    expect(validateGestureMotion('sixseven', validMotion, 0.3)).toBe(true);
    expect(validateGestureMotion('sixseven', invalidMotion, 0.3)).toBe(false);
  });

  it('should allow any motion for zoom gesture', () => {
    // ARRANGE: Various motion patterns
    const horizontalMotion = { horizontal: 0.5, vertical: 0.1 };
    const verticalMotion = { horizontal: 0.1, vertical: 0.5 };
    const combinedMotion = { horizontal: 0.2, vertical: 0.2 };

    // ACT & ASSERT: All should be valid if total exceeds threshold
    expect(validateGestureMotion('zoom', horizontalMotion, 0.3)).toBe(true);
    expect(validateGestureMotion('zoom', verticalMotion, 0.3)).toBe(true);
    expect(validateGestureMotion('zoom', combinedMotion, 0.3)).toBe(true);
  });

  it('should allow any motion for pan gesture', () => {
    // ARRANGE: Various motion patterns
    const horizontalMotion = { horizontal: 0.5, vertical: 0.1 };
    const verticalMotion = { horizontal: 0.1, vertical: 0.5 };
    const combinedMotion = { horizontal: 0.2, vertical: 0.2 };

    // ACT & ASSERT: All should be valid if total exceeds threshold
    expect(validateGestureMotion('pan', horizontalMotion, 0.3)).toBe(true);
    expect(validateGestureMotion('pan', verticalMotion, 0.3)).toBe(true);
    expect(validateGestureMotion('pan', combinedMotion, 0.3)).toBe(true);
  });

  it('should always validate "none" gesture', () => {
    // ARRANGE: Any motion (even no motion)
    const noMotion = { horizontal: 0, vertical: 0 };
    const someMotion = { horizontal: 0.5, vertical: 0.5 };

    // ACT & ASSERT: "none" should always be valid
    expect(validateGestureMotion('none', noMotion, 0.3)).toBe(true);
    expect(validateGestureMotion('none', someMotion, 0.3)).toBe(true);
  });

  it('should use custom threshold when provided', () => {
    // ARRANGE: Motion with value of 0.5
    const motion = { horizontal: 0.5, vertical: 0.1 };

    // ACT & ASSERT: Different thresholds
    expect(validateGestureMotion('swipe_left', motion, 0.4)).toBe(true); // 0.5 > 0.4
    expect(validateGestureMotion('swipe_left', motion, 0.6)).toBe(false); // 0.5 < 0.6
  });

  it('should use default threshold of 0.3 when not provided', () => {
    // ARRANGE: Motion slightly above and below 0.3
    const aboveThreshold = { horizontal: 0.35, vertical: 0.1 };
    const belowThreshold = { horizontal: 0.25, vertical: 0.1 };

    // ACT & ASSERT: Should use 0.3 as default
    expect(validateGestureMotion('swipe_left', aboveThreshold)).toBe(true);
    expect(validateGestureMotion('swipe_left', belowThreshold)).toBe(false);
  });

  it('should return true for unknown gestures', () => {
    // ARRANGE: Unknown gesture type
    const anyMotion = { horizontal: 0.5, vertical: 0.5 };

    // ACT & ASSERT: Unknown gestures should default to true
    expect(validateGestureMotion('unknown_gesture', anyMotion, 0.3)).toBe(true);
    expect(validateGestureMotion('', anyMotion, 0.3)).toBe(true);
  });

  it('should validate zoom/pan with sum of horizontal and vertical', () => {
    // ARRANGE: Motion where individual components are below threshold but sum is above
    const motion = { horizontal: 0.2, vertical: 0.2 };
    const threshold = 0.3;

    // ACT & ASSERT: Sum (0.4) should exceed threshold (0.3)
    expect(validateGestureMotion('zoom', motion, threshold)).toBe(true);
    expect(validateGestureMotion('pan', motion, threshold)).toBe(true);
  });
});
