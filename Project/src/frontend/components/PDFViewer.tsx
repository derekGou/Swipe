'use client'

import React, { useCallback, useEffect, useRef, useState } from 'react'
import { pdfjs } from 'react-pdf'
import type {
  PDFDocumentProxy,
  PDFDocumentLoadingTask,
  RenderTask,
} from 'pdfjs-dist/types/src/display/api'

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
  const [containerSize, setContainerSize] = useState({
    width: 0,
    height: 0,
  })
  const [pdfInstance, setPdfInstance] = useState<PDFDocumentProxy | null>(null)
  const [imageCache, setImageCache] = useState<Record<number, string>>({})
  const [displayedPage, setDisplayedPage] = useState(
    Math.max(1, pageNumber ?? 1)
  )

  const containerRef = useRef<HTMLDivElement>(null)
  const pdfTaskRef = useRef<PDFDocumentLoadingTask | null>(null)
  const renderTaskRef = useRef<RenderTask | null>(null)
  const loadingPagesRef = useRef<Set<number>>(new Set())
  const sizeSignatureRef = useRef<string>('')
  const imageCacheRef = useRef<Record<number, string>>({})
  const onDocumentLoadRef = useRef(onDocumentLoad)

  // Keep refs in sync
  useEffect(() => {
    imageCacheRef.current = imageCache
  }, [imageCache])

  useEffect(() => {
    onDocumentLoadRef.current = onDocumentLoad
  }, [onDocumentLoad])

  useEffect(() => {
    const node = containerRef.current
    if (!node) {
      return
    }

    let timeoutId: NodeJS.Timeout
    let lastWidth = 0
    let lastHeight = 0

    const updateSize = () => {
      clearTimeout(timeoutId)
      timeoutId = setTimeout(() => {
        // Round to nearest 10 pixels to prevent tiny fluctuations
        const newWidth = Math.round(node.clientWidth / 10) * 10
        const newHeight = Math.round(node.clientHeight / 10) * 10

        // Only update if change is significant (more than 10px)
        if (Math.abs(newWidth - lastWidth) >= 10 || Math.abs(newHeight - lastHeight) >= 10) {
          lastWidth = newWidth
          lastHeight = newHeight
          setContainerSize({
            width: newWidth,
            height: newHeight,
          })
        }
      }, 200)
    }

    const resizeObserver = new ResizeObserver(updateSize)
    resizeObserver.observe(node)
    updateSize()

    return () => {
      clearTimeout(timeoutId)
      resizeObserver.disconnect()
    }
  }, [])

  useEffect(() => {
    if (!file) {
      setPdfInstance(null)
      setImageCache({})
      setDisplayedPage(1)
      return
    }

    let cancelled = false
    const loadPdf = async () => {
      try {
        let source: Parameters<typeof pdfjs.getDocument>[0]
        if (typeof file === 'string') {
          source = file
        } else if (file instanceof Blob) {
          const buffer = await file.arrayBuffer()
          source = { data: buffer }
        } else {
          source = file as never
        }
        const loadingTask = pdfjs.getDocument(source)
        pdfTaskRef.current = loadingTask
        const doc = await loadingTask.promise
        if (!cancelled) {
          setPdfInstance(doc)
          onDocumentLoadRef.current?.(doc.numPages)
          setImageCache({})
          setDisplayedPage(Math.max(1, pageNumber ?? 1))
        }
      } catch (err) {
        console.error('Failed to load PDF', err)
      }
    }

    loadPdf()

    return () => {
      cancelled = true
      renderTaskRef.current?.cancel()
      pdfTaskRef.current?.destroy()
    }
  }, [file])

  const ensurePageImage = useCallback(
    async (
      pageNum: number,
      options: { setActive?: boolean; force?: boolean } = {}
    ) => {
      const { setActive = false, force = false } = options
      if (
        !pdfInstance ||
        !containerSize.width ||
        !containerSize.height ||
        pageNum < 1 ||
        pageNum > pdfInstance.numPages
      ) {
        return
      }
      // Use ref to check cache without including in dependencies
      if (!force && imageCacheRef.current[pageNum]) {
        if (setActive) {
          setDisplayedPage(pageNum)
        }
        return
      }
      if (loadingPagesRef.current.has(pageNum)) {
        return
      }
      loadingPagesRef.current.add(pageNum)
      try {
        const page = await pdfInstance.getPage(pageNum)
        const widthScale = containerSize.width / page.view[2]
        const heightScale = containerSize.height / page.view[3]
        const scaleValue = Math.min(widthScale, heightScale) || 1
        const viewport = page.getViewport({ scale: scaleValue })
        const canvas = document.createElement('canvas')
        const pixelRatio = window.devicePixelRatio || 1
        const ctx = canvas.getContext('2d', { alpha: false })
        canvas.width = viewport.width * pixelRatio
        canvas.height = viewport.height * pixelRatio
        canvas.style.width = `${viewport.width}px`
        canvas.style.height = `${viewport.height}px`
        ctx?.scale(pixelRatio, pixelRatio)
        const renderTask = page.render({
          canvasContext: ctx as CanvasRenderingContext2D,
          viewport,
          canvas,
        })
        renderTaskRef.current = renderTask
        await renderTask.promise
        const dataUrl = canvas.toDataURL('image/png', 0.92)
        setImageCache((prev) => ({ ...prev, [pageNum]: dataUrl }))
        if (setActive) {
          setDisplayedPage(pageNum)
        }
      } catch (err) {
        console.warn('Failed to render page', err)
      } finally {
        loadingPagesRef.current.delete(pageNum)
      }
    },
    [containerSize.height, containerSize.width, pdfInstance]
  )

  useEffect(() => {
    if (!pdfInstance) {
      return
    }
    const target = Math.max(1, pageNumber ?? 1)
    if (imageCacheRef.current[target]) {
      setDisplayedPage(target)
    } else {
      ensurePageImage(target, { setActive: true })
    }
  }, [ensurePageImage, pageNumber, pdfInstance])

  useEffect(() => {
    if (!pdfInstance) {
      return
    }
    const next = Math.max(1, (pageNumber ?? 1) + 1)
    if (next <= pdfInstance.numPages) {
      ensurePageImage(next)
    }
  }, [ensurePageImage, pageNumber, pdfInstance])

  useEffect(() => {
    if (!containerSize.width || !containerSize.height) {
      return
    }
    const signature = `${Math.round(containerSize.width)}x${Math.round(
      containerSize.height
    )}`
    if (sizeSignatureRef.current !== signature) {
      sizeSignatureRef.current = signature
      setImageCache({})
      if (pdfInstance) {
        ensurePageImage(Math.max(1, pageNumber ?? 1), {
          setActive: true,
          force: true,
        })
      }
    }
  }, [
    containerSize.height,
    containerSize.width,
    ensurePageImage,
    pageNumber,
    pdfInstance,
  ])

  if (!file) {
    return (
      <div className="w-full h-full flex items-center justify-center text-sm text-muted-foreground">
        Upload a PDF to preview it here.
      </div>
    )
  }

  const activeImage = imageCache[displayedPage]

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
        }}
      >
        {activeImage ? (
          // eslint-disable-next-line @next/next/no-img-element
          <img
            src={activeImage}
            alt={`Page ${displayedPage}`}
            style={{
              display: 'block',
              maxWidth: '100%',
              maxHeight: '100%',
              imageRendering: 'crisp-edges',
              backfaceVisibility: 'hidden',
              transform: 'translateZ(0)',
            }}
          />
        ) : (
          <div className="text-sm text-muted-foreground">Loading page...</div>
        )}
      </div>
    </div>
  )
}

export default PDFViewer
