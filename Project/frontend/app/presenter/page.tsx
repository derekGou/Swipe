'use client'

import React, {
  useCallback,
  useEffect,
  useMemo,
  useRef,
  useState,
} from 'react'
import dynamic from 'next/dynamic'

const PDFViewer = dynamic<{
  file?: File | string | null
  scrollable?: boolean
  pageNumber?: number
  onDocumentLoad?: (numPages: number) => void
  scale?: number
  panX?: number
  panY?: number
}>(() => import('../../components/PDFViewer').then((mod) => mod.default), {
  ssr: false,
})

const GestureCamera = dynamic(() => import('../../components/GestureCamera'), {
  ssr: false,
})

type PresentationMessage =
  | { type: 'REQUEST_STATE'; senderId: string }
  | { type: 'FILE_URL'; senderId: string; url: string }
  | {
      type: 'PAGE_UPDATE'
      senderId: string
      page: number
      totalPages: number
    }
  | { type: 'END_SESSION'; senderId: string }

const CHANNEL_NAME = 'presentation-control'

export default function PresenterPage() {
  const [pdfUrl, setPdfUrl] = useState<string | null>(null)
  const [currentPage, setCurrentPage] = useState(1)
  const [totalPages, setTotalPages] = useState(1)
  const [scale, setScale] = useState(1.0)
  const [panX, setPanX] = useState(0)
  const [panY, setPanY] = useState(0)
  const channelRef = useRef<BroadcastChannel | null>(null)
  const latestTotalsRef = useRef(1)
  const windowId = useMemo(() => crypto.randomUUID(), [])

  const sendMessage = useCallback(
    (message: Omit<PresentationMessage, 'senderId'>) => {
      channelRef.current?.postMessage({ ...message, senderId: windowId })
    },
    [windowId]
  )

  const goToPage = useCallback(
    (updater: number | ((prev: number) => number)) => {
      setCurrentPage((prevPage) => {
        const total = latestTotalsRef.current || 1
        const target =
          typeof updater === 'function' ? updater(prevPage) : updater
        const next = Math.max(1, Math.min(target, total))
        if (next !== prevPage) {
          sendMessage({ type: 'PAGE_UPDATE', page: next, totalPages: total } as Omit<PresentationMessage, 'senderId'>)
        }
        return next
      })
    },
    [sendMessage]
  )

  const handleDocumentLoad = useCallback(
    (numPages: number) => {
      latestTotalsRef.current = numPages
      setTotalPages(numPages)
      setCurrentPage((prevPage) => {
        const next = Math.min(prevPage, numPages)
        sendMessage({ type: 'PAGE_UPDATE', page: next, totalPages: numPages } as Omit<PresentationMessage, 'senderId'>)
        return next
      })
    },
    [sendMessage]
  )

  const handlePresenterExit = useCallback(() => {
    sendMessage({ type: 'END_SESSION' })
    window.close()
  }, [sendMessage])

  const handleZoomIn = useCallback(() => {
    setScale((prevScale) => Math.min(prevScale + 0.2, 3.0))
  }, [])

  const handleZoomOut = useCallback(() => {
    setScale((prevScale) => Math.max(prevScale - 0.2, 0.5))
  }, [])

  const handlePan = useCallback(() => {
    // Pan gesture moves the view in a circular pattern for demonstration
    // In a more advanced implementation, this could track hand position
    const panAmount = 80
    setPanX((prev) => {
      // Cycle through different pan positions
      if (prev === 0) return panAmount
      if (prev === panAmount) return 0
      if (prev === -panAmount) return 0
      return -panAmount
    })
    setPanY((prev) => {
      if (prev === 0) return panAmount
      if (prev === panAmount) return 0
      if (prev === -panAmount) return 0
      return -panAmount
    })
  }, [])

  const resetZoomAndPan = useCallback(() => {
    setScale(1.0)
    setPanX(0)
    setPanY(0)
  }, [])

  const handleGesture = useCallback(
    (gesture: string) => {
      switch (gesture) {
        case 'swipe_left':
          // Swipe left = next slide (gestures are mirrored)
          goToPage((prev) => prev + 1)
          resetZoomAndPan() // Reset zoom when changing slides
          break
        case 'swipe_right':
          // Swipe right = previous slide (gestures are mirrored)
          goToPage((prev) => prev - 1)
          resetZoomAndPan() // Reset zoom when changing slides
          break
        // ================================================================
        // ZOOM GESTURE TEMPORARILY DISABLED FOR TESTING
        // ================================================================
        // Uncomment the code below to re-enable zoom gesture detection
        // ================================================================
        // case 'zoom':
        //   // Zoom gesture: if not zoomed, zoom in; if already zoomed, zoom out
        //   if (scale <= 1.0) {
        //     handleZoomIn()
        //   } else {
        //     handleZoomOut()
        //   }
        //   break
        // ================================================================
        case 'zoomin':
          handleZoomIn()
          break
        case 'zoomout':
          handleZoomOut()
          break
        case 'pan':
          handlePan()
          break
        default:
          break
      }
    },
    [goToPage, handleZoomIn, handleZoomOut, handlePan, resetZoomAndPan, scale]
  )

  useEffect(() => {
    latestTotalsRef.current = totalPages
  }, [totalPages])

  useEffect(() => {
    const channel = new BroadcastChannel(CHANNEL_NAME)
    channelRef.current = channel

    const handleMessage = (event: MessageEvent<PresentationMessage>) => {
      const data = event.data
      if (!data || data.senderId === windowId) {
        return
      }
      switch (data.type) {
        case 'FILE_URL':
          setPdfUrl(data.url)
          break
        case 'PAGE_UPDATE':
          if (typeof data.page === 'number') {
            setCurrentPage(data.page)
          }
          if (typeof data.totalPages === 'number') {
            latestTotalsRef.current = data.totalPages
            setTotalPages(data.totalPages)
          }
          break
        case 'END_SESSION':
          window.close()
          break
        default:
          break
      }
    }

    channel.addEventListener('message', handleMessage)
    channel.postMessage({ type: 'REQUEST_STATE', senderId: windowId })

    return () => {
      channel.removeEventListener('message', handleMessage)
      channel.close()
    }
  }, [windowId])

  useEffect(() => {
    const handleKey = (e: KeyboardEvent) => {
      if (e.key === 'ArrowRight' || e.key === 'ArrowDown' || e.key === ' ') {
        e.preventDefault()
        goToPage((prev) => prev + 1)
      } else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') {
        e.preventDefault()
        goToPage((prev) => prev - 1)
      } else if (e.key === '+' || e.key === '=') {
        e.preventDefault()
        handleZoomIn()
      } else if (e.key === '-' || e.key === '_') {
        e.preventDefault()
        handleZoomOut()
      } else if (e.key === '0' || e.key === 'r' || e.key === 'R') {
        e.preventDefault()
        resetZoomAndPan()
      }
    }
    window.addEventListener('keydown', handleKey)
    return () => window.removeEventListener('keydown', handleKey)
  }, [goToPage, handleZoomIn, handleZoomOut, resetZoomAndPan])

  return (
    <main className="w-full h-screen flex bg-secondary-foreground text-background">
      <section className="w-[30%] h-full bg-secondary-foreground flex items-center justify-center p-4">
        <GestureCamera onGesture={handleGesture} currentScale={scale} />
      </section>
      <section className="flex-1 h-full relative bg-tertiary flex flex-col">
        <div className="absolute top-4 right-4 flex gap-3 z-10">
          <button
            className="px-4 py-2 rounded bg-tertiary text-secondary-foreground hover:opacity-90 transition"
            onClick={() => goToPage((prev) => prev - 1)}
          >
            Previous
          </button>
          <button
            className="px-4 py-2 rounded bg-primary text-background hover:bg-primary-hover transition"
            onClick={() => goToPage((prev) => prev + 1)}
          >
            Next
          </button>
          <button
            className="px-4 py-2 rounded bg-destructive text-background hover:opacity-90 transition"
            onClick={handlePresenterExit}
          >
            End
          </button>
        </div>

        {/* Zoom and Pan Controls */}
        <div className="absolute top-4 left-4 flex flex-col gap-2 z-10">
          <button
            className="px-3 py-2 rounded bg-tertiary text-secondary-foreground hover:opacity-90 transition text-sm"
            onClick={handleZoomIn}
            title="Zoom In (or use zoom in gesture)"
          >
            🔍 +
          </button>
          <button
            className="px-3 py-2 rounded bg-tertiary text-secondary-foreground hover:opacity-90 transition text-sm"
            onClick={handleZoomOut}
            title="Zoom Out (or use zoom out gesture)"
          >
            🔍 −
          </button>
          <button
            className="px-3 py-2 rounded bg-tertiary text-secondary-foreground hover:opacity-90 transition text-sm"
            onClick={resetZoomAndPan}
            title="Reset Zoom & Pan"
          >
            ⟲
          </button>
          <div className="px-3 py-2 rounded bg-black/50 text-white text-xs text-center">
            {(scale * 100).toFixed(0)}%
          </div>
        </div>
        <div
          className="flex-1 flex items-center justify-center px-6 cursor-pointer"
          onClick={() => goToPage((prev) => prev + 1)}
        >
          <div className="w-full h-full max-w-5xl">
            <PDFViewer
              file={pdfUrl}
              pageNumber={currentPage}
              scrollable={false}
              onDocumentLoad={handleDocumentLoad}
              scale={scale}
              panX={panX}
              panY={panY}
            />
          </div>
        </div>
        <footer className="py-4 text-center text-sm text-secondary-foreground/70 bg-tertiary">
          Use gestures: Swipe (navigate) | Zoom (toggles) | Pan (when zoomed) | Or use arrow keys and buttons
        </footer>
      </section>
    </main>
  )
}

