'use client'

import React, { useEffect, useMemo, useRef, useState } from 'react'
import { pdfjs, Document, Page } from 'react-pdf'

// Use local worker file from public folder
pdfjs.GlobalWorkerOptions.workerSrc = '/pdf.worker.mjs'

interface PDFViewerProps {
  file?: File | Blob | string | null
  scrollable?: boolean
  pageNumber?: number
  onDocumentLoad?: (numPages: number) => void
  scale?: number
  panX?: number
  panY?: number
}

const PDFViewer: React.FC<PDFViewerProps> = ({
  file,
  scrollable = false,
  pageNumber = 1,
  onDocumentLoad,
  scale: externalScale,
  panX: externalPanX,
  panY: externalPanY,
}) => {
  const [internalScale] = useState<number>(1.0)
  const [internalPanX] = useState(0)
  const [internalPanY] = useState(0)

  // Use external props if provided, otherwise use internal state
  const scale = externalScale ?? internalScale
  const panX = externalPanX ?? internalPanX
  const panY = externalPanY ?? internalPanY
  const [pageDimensions, setPageDimensions] = useState<{
    width: number
    height: number
  } | null>(null)
  const [containerSize, setContainerSize] = useState({
    width: 0,
    height: 0,
  })

  const containerRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const node = containerRef.current
    if (!node) {
      return
    }

    const updateSize = () => {
      setContainerSize({
        width: node.clientWidth,
        height: node.clientHeight,
      })
    }

    const resizeObserver = new ResizeObserver(updateSize)
    resizeObserver.observe(node)
    updateSize()

    return () => resizeObserver.disconnect()
  }, [])

  const onDocumentLoadSuccess = ({ numPages }: { numPages: number }) => {
    onDocumentLoad?.(numPages)
  }

  const handlePageLoadSuccess = (page: pdfjs.PDFPageProxy) => {
    const viewport = page.getViewport({ scale: 1 })
    setPageDimensions({
      width: viewport.width,
      height: viewport.height,
    })
  }

  const effectiveWidthLimit =
    containerSize.width > 0 ? containerSize.width : 1000
  const effectiveHeightLimit =
    containerSize.height > 0 ? containerSize.height : 600

  const fittedWidth = useMemo(() => {
    if (!pageDimensions) {
      return effectiveWidthLimit
    }
    const widthScale = effectiveWidthLimit / pageDimensions.width
    const heightScale = effectiveHeightLimit / pageDimensions.height
    const fitScale = Math.min(widthScale, heightScale)
    return pageDimensions.width * fitScale
  }, [pageDimensions, effectiveWidthLimit, effectiveHeightLimit])

  const pageWidth = Math.max(fittedWidth, 1)
  const resolvedPage = Math.max(1, pageNumber ?? 1)

  if (!file) {
    return (
      <div className="w-full h-full flex items-center justify-center text-sm text-muted-foreground">
        Upload a PDF to preview it here.
      </div>
    )
  }

  return (
    <div
      ref={containerRef}
      className={`w-full h-full flex items-center justify-center ${
        scrollable ? 'overflow-auto' : 'overflow-hidden'
      }`}
      style={{
        position: 'relative',
        width: '100%',
        height: '100%',
      }}
    >
      <div
        style={{
          transform: `translate(${panX}px, ${panY}px) scale(${scale})`,
          transformOrigin: 'center center',
          transition: 'transform 0.3s ease-out',
        }}
      >
        <Document file={file} onLoadSuccess={onDocumentLoadSuccess}>
          <Page
            pageNumber={resolvedPage}
            width={pageWidth}
            onLoadSuccess={handlePageLoadSuccess}
            renderTextLayer={false}
            renderAnnotationLayer={false}
          />
        </Document>
      </div>
    </div>
  )
}

export default PDFViewer
