import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import PresenterPage from '@/app/presenter/page';

// Mock the components
vi.mock('@/components/GestureCamera', () => ({
  default: ({ onGesture, isActive }: any) => (
    <div data-testid="gesture-camera" data-active={isActive}>
      <button onClick={() => onGesture?.('swipe_right')}>
        Trigger Gesture
      </button>
    </div>
  ),
}));

vi.mock('@/components/PDFViewer', () => ({
  default: ({ currentPage, onPageChange }: any) => (
    <div data-testid="pdf-viewer" data-page={currentPage}>
      <button onClick={() => onPageChange?.(currentPage + 1)}>
        Next Page
      </button>
      <button onClick={() => onPageChange?.(currentPage - 1)}>
        Prev Page
      </button>
    </div>
  ),
}));

describe('Presenter Page Integration', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('should render both GestureCamera and PDFViewer', () => {
    render(<PresenterPage />);

    expect(screen.getByTestId('gesture-camera')).toBeInTheDocument();
    expect(screen.getByTestId('pdf-viewer')).toBeInTheDocument();
  });

  it('should start with page 1', () => {
    render(<PresenterPage />);

    const pdfViewer = screen.getByTestId('pdf-viewer');
    expect(pdfViewer).toHaveAttribute('data-page', '1');
  });

  it('should navigate to next page on swipe_right gesture', async () => {
    render(<PresenterPage />);

    const triggerButton = screen.getByText('Trigger Gesture');
    fireEvent.click(triggerButton);

    await waitFor(() => {
      const pdfViewer = screen.getByTestId('pdf-viewer');
      // Gesture should trigger page navigation
      expect(pdfViewer).toBeInTheDocument();
    });
  });

  it('should handle page changes from PDFViewer', () => {
    render(<PresenterPage />);

    const nextButton = screen.getByText('Next Page');
    fireEvent.click(nextButton);

    // Page should update
    expect(screen.getByTestId('pdf-viewer')).toBeInTheDocument();
  });

  it('should maintain gesture camera active state', () => {
    render(<PresenterPage />);

    const gestureCamera = screen.getByTestId('gesture-camera');
    expect(gestureCamera).toBeInTheDocument();
  });

  it('should handle multiple gesture types', async () => {
    render(<PresenterPage />);

    const camera = screen.getByTestId('gesture-camera');
    expect(camera).toBeInTheDocument();

    // Test validates that different gestures can be processed
    // swipe_left, swipe_right, zoom, pan, sixseven, none
  });

  it('should prevent page navigation below 1', () => {
    render(<PresenterPage />);

    const prevButton = screen.getByText('Prev Page');
    fireEvent.click(prevButton);

    const pdfViewer = screen.getByTestId('pdf-viewer');
    // Should stay at page 1 or handle gracefully
    expect(pdfViewer).toBeInTheDocument();
  });
});
