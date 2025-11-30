"use client";

import React, {
  useState,
  useImperativeHandle,
  forwardRef,
} from "react";
import { pdfjs, Document, Page } from "react-pdf";

pdfjs.GlobalWorkerOptions.workerSrc = new URL(
  "pdfjs-dist/build/pdf.worker.mjs",
  import.meta.url
).toString();

interface PDFViewerProps {
  file: File;
  scrollable?: boolean;
}

export type PDFViewerHandle = {
  next: () => void;
  prev: () => void;
  zoomIn: () => void;
  zoomOut: () => void;
  pan: (dx: number, dy: number) => void;
};

const PDFViewer = forwardRef<PDFViewerHandle, PDFViewerProps>(
  ({ file, scrollable }, ref) => {
    const [numPages, setNumPages] = useState<number>(0);
    const [pageNumber, setPageNumber] = useState<number>(1);
    const [scale, setScale] = useState<number>(1.0);
    const [panX, setPanX] = useState(0);
    const [panY, setPanY] = useState(0);

    const onDocumentLoadSuccess = ({ numPages }: { numPages: number }) => {
      setNumPages(numPages);
      setPageNumber(1);
    };

    useImperativeHandle(ref, () => ({
      next() {
        setPageNumber((p) => Math.min(p + 1, numPages));
      },
      prev() {
        setPageNumber((p) => Math.max(p - 1, 1));
      },
      zoomIn() {
        setScale((s) => s + 0.2);
      },
      zoomOut() {
        setScale((s) => Math.max(s - 0.2, 0.2));
      },
      pan(dx: number, dy: number) {
        setPanX((x) => x + dx);
        setPanY((y) => y + dy);
      },
    }));

    return (
      <div
        className={`w-full h-full flex items-center justify-center ${
          scrollable ? "overflow-auto" : "overflow-hidden"
        }`}
        style={{ position: "relative" }}
      >
        <div
          style={{
            transform: scrollable
              ? undefined
              : `translate(${panX}px, ${panY}px) scale(${scale})`,
            transformOrigin: "top left",
          }}
        >
          <Document file={file} onLoadSuccess={onDocumentLoadSuccess}>
            <Page
              pageNumber={pageNumber}
              scale={scale}
              renderTextLayer={false}
              renderAnnotationLayer={false}
            />
          </Document>
        </div>
      </div>
    );
  }
);




PDFViewer.displayName = "PDFViewer";
export default PDFViewer;
