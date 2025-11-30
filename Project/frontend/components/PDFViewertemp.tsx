'use client'

import React, { useEffect, useMemo, useRef, useState } from 'react'
import { pdfjs, Document, Page } from 'react-pdf'

pdfjs.GlobalWorkerOptions.workerSrc = new URL(
  'pdfjs-dist/build/pdf.worker.mjs',
  import.meta.url
).toString()

interface PDFViewerProps {
  file?: File | Blob | string | null
  scrollable?: boolean
  pageNumber?: number
  onDocumentLoad?: (numPages: number) => void
}

const PDFViewer: React.FC<PDFViewerProps> = ({
  file,
  scrollable = false,
  pageNumber = 1,
  onDocumentLoad,
}) => {
  const [scale, setScale] = useState<number>(1.0)
  const [panX, setPanX] = useState(0)
  const [panY, setPanY] = useState(0)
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
          transformOrigin: 'top left',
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
