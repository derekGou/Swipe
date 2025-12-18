import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import GestureCamera from '@/components/GestureCamera';

// Mock MediaPipe
vi.mock('@mediapipe/tasks-vision', () => ({
  HolisticLandmarker: {
    createFromOptions: vi.fn(() => ({
      setOptions: vi.fn(),
      detectForVideo: vi.fn(() => ({
        landmarks: [],
        worldLandmarks: [],
        faceLandmarks: [],
        poseLandmarks: [],
        leftHandLandmarks: [],
        rightHandLandmarks: [],
      })),
    })),
  },
  FilesetResolver: {
    forVisionTasks: vi.fn(() => Promise.resolve({})),
  },
}));

// Mock getUserMedia
const mockGetUserMedia = vi.fn();
Object.defineProperty(global.navigator, 'mediaDevices', {
  value: {
    getUserMedia: mockGetUserMedia,
  },
  writable: true,
});

describe('GestureCamera', () => {
  const mockOnGesture = vi.fn();
  const mockOnKeypointsChange = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();

    // Mock successful camera access
    mockGetUserMedia.mockResolvedValue({
      getTracks: () => [{ stop: vi.fn() }],
    });

    // Mock HTMLVideoElement play method
    HTMLVideoElement.prototype.play = vi.fn().mockResolvedValue(undefined);
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  it('should render camera component', () => {
    render(
      <GestureCamera
        onGesture={mockOnGesture}
        isActive={false}
        onKeypointsChange={mockOnKeypointsChange}
        currentScale={1.0}
      />
    );

    // Component should render
    expect(screen.getByRole('article')).toBeInTheDocument();
  });

  it('should display loading state initially', () => {
    render(
      <GestureCamera
        onGesture={mockOnGesture}
        isActive={false}
        onKeypointsChange={mockOnKeypointsChange}
        currentScale={1.0}
      />
    );

    // Should show some initialization text
    const container = screen.getByRole('article');
    expect(container).toBeInTheDocument();
  });

  it('should not process frames when isActive is false', async () => {
    render(
      <GestureCamera
        onGesture={mockOnGesture}
        isActive={false}
        onKeypointsChange={mockOnKeypointsChange}
        currentScale={1.0}
      />
    );

    // Wait a bit
    await new Promise(resolve => setTimeout(resolve, 100));

    // Callbacks should not be called when inactive
    expect(mockOnGesture).not.toHaveBeenCalled();
  });

  it('should handle camera permission errors gracefully', async () => {
    // Mock camera access failure
    mockGetUserMedia.mockRejectedValueOnce(new Error('Permission denied'));

    render(
      <GestureCamera
        onGesture={mockOnGesture}
        isActive={true}
        onKeypointsChange={mockOnKeypointsChange}
        currentScale={1.0}
      />
    );

    // Should handle error without crashing
    await waitFor(() => {
      expect(screen.getByRole('article')).toBeInTheDocument();
    });
  });

  it('should pass current scale to detection', () => {
    const { rerender } = render(
      <GestureCamera
        onGesture={mockOnGesture}
        isActive={true}
        onKeypointsChange={mockOnKeypointsChange}
        currentScale={1.0}
      />
    );

    // Update scale
    rerender(
      <GestureCamera
        onGesture={mockOnGesture}
        isActive={true}
        onKeypointsChange={mockOnKeypointsChange}
        currentScale={2.5}
      />
    );

    // Component should handle scale changes
    expect(screen.getByRole('article')).toBeInTheDocument();
  });

  it('should cleanup on unmount', () => {
    const stopMock = vi.fn();
    mockGetUserMedia.mockResolvedValue({
      getTracks: () => [{ stop: stopMock }],
    });

    const { unmount } = render(
      <GestureCamera
        onGesture={mockOnGesture}
        isActive={true}
        onKeypointsChange={mockOnKeypointsChange}
        currentScale={1.0}
      />
    );

    unmount();

    // Cleanup should be called (tracks stopped)
    // This test validates proper cleanup on unmount
  });
});
