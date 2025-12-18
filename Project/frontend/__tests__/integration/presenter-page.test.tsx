import { describe, it, expect, beforeEach } from 'vitest';
import { render, screen } from '@testing-library/react';
import PresenterPage from '@/app/presenter/page';

describe('Presenter Page Integration', () => {
  beforeEach(() => {
    // Reset any state before each test
  });

  it('should render the page with main sections', () => {
    render(<PresenterPage />);

    // Check that the main container is rendered
    const main = screen.getByRole('main');
    expect(main).toBeInTheDocument();
  });

  it('should render navigation buttons', () => {
    render(<PresenterPage />);

    // Check for navigation buttons
    expect(screen.getByText('Previous')).toBeInTheDocument();
    expect(screen.getByText('Next')).toBeInTheDocument();
    expect(screen.getByText('End')).toBeInTheDocument();
  });

  it('should render zoom controls', () => {
    render(<PresenterPage />);

    // Check for zoom buttons by title attribute
    expect(screen.getByTitle('Zoom In (or use zoom in gesture)')).toBeInTheDocument();
    expect(screen.getByTitle('Zoom Out (or use zoom out gesture)')).toBeInTheDocument();
    expect(screen.getByTitle('Reset Zoom & Pan')).toBeInTheDocument();
  });

  it('should display zoom percentage', () => {
    render(<PresenterPage />);

    // Check that the zoom percentage is displayed
    expect(screen.getByText('100%')).toBeInTheDocument();
  });

  it('should render instruction footer', () => {
    render(<PresenterPage />);

    // Check for the footer with instructions
    expect(screen.getByText(/Use gestures:/)).toBeInTheDocument();
  });

  it('should have proper page structure', () => {
    const { container } = render(<PresenterPage />);

    // Verify main sections are present
    const sections = container.querySelectorAll('section');
    expect(sections.length).toBe(2); // GestureCamera section and PDFViewer section
  });

  it('should render without crashing', () => {
    const { container } = render(<PresenterPage />);
    expect(container).toBeTruthy();
  });
});
