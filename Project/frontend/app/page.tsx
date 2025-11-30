"use client";

import React, { useCallback, useEffect, useRef, useState } from "react";
import { ChevronLeft, ChevronRight } from "lucide-react";
import dynamic from "next/dynamic";
import type { PDFViewerHandle } from "../components/PDFViewertemp";

// Dynamically import the PDFViewer to avoid SSR issues
const PDFViewer = dynamic<{ file: File; scrollable?: boolean; ref?: React.Ref<PDFViewerHandle> }>(
  () => import("../components/PDFViewertemp").then((mod) => mod.default),
  { ssr: false }
);

const SLIDES = [
  { id: 0, title: "Welcome to Swipe", body: "We are a blah blah blah, overview;" },
  { id: 1, title: "Upload a PDF", body: "Start by uploading a PDF in the viewer." },
  { id: 2, title: "To Start, Give a Thumbs Up!", body: "", notes: "Test your gestures here." },
  { id: 3, title: "Setup Complete", body: "Would you like to begin presentation?" },
];

export default function WelcomeSlidesPage() {
  const [index, setIndex] = useState<number>(0);
  const [pdfFile, setPdfFile] = useState<File | null>(null);
  const [presentationMode, setPresentationMode] = useState(false);

  const [cameraActive, setCameraActive] = useState(false);
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const cameraWindowRef = useRef<Window | null>(null);
  const presenterStreamRef = useRef<MediaStream | null>(null);
  const pdfViewerRef = useRef<PDFViewerHandle | null>(null);
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const slideCount = SLIDES.length;
  const clampIndex = useCallback((i: number) => Math.max(0, Math.min(i, slideCount - 1)), [slideCount]);
  const dotDisabled = (i: number) => i > 1 && !pdfFile;

  const goTo = useCallback((i: number) => {
    if (i > 1 && !pdfFile) { alert("Please upload a PDF before continuing."); return; }
    setIndex(clampIndex(i));
  }, [clampIndex, pdfFile]);

  const next = useCallback(() => {
    const newIndex = clampIndex(index + 1);
    if (newIndex > 1 && !pdfFile) { alert("Please upload a PDF before continuing."); return; }
    setIndex(newIndex);
  }, [clampIndex, index, pdfFile]);

  const prev = useCallback(() => setIndex((i) => clampIndex(i - 1)), [clampIndex]);

  const stopCamera = () => {
    if (videoRef.current?.srcObject) {
      (videoRef.current.srcObject as MediaStream).getTracks().forEach(t => t.stop());
      videoRef.current.srcObject = null;
    }
    if (presenterStreamRef.current) {
      presenterStreamRef.current.getTracks().forEach(t => t.stop());
      presenterStreamRef.current = null;
    }
  };

  const deletePdf = () => {
    setPdfFile(null);
    if (fileInputRef.current) fileInputRef.current.value = "";
  };

  // Open presenter window with camera + PDFViewer
  const openPresenterWindow = () => {
    if (!pdfFile) return;

    if (cameraWindowRef.current && !cameraWindowRef.current.closed) {
      cameraWindowRef.current.focus();
      return;
    }

    const win = window.open("", "PresenterWindow", "width=1400,height=900,resizable=yes");
    if (!win) return;

    cameraWindowRef.current = win;
    const doc = win.document;

    // Clear DOM
    doc.head.innerHTML = "";
    doc.body.innerHTML = "";

    // Styles
    const style = doc.createElement("style");
    style.textContent = `
      html, body {
        margin: 0;
        padding: 0;
        width: 100%;
        height: 100%;
        display: flex;
        overflow: hidden;
        background: black;
      }
      #camera { width: 35vw; height: 100vh; display: flex; align-items: center; justify-content: center; background: black; }
      #pdf { flex: 1; height: 100vh; background: #111; display: flex; justify-content: center; align-items: center; }
      video { width: 100%; height: 100%; object-fit: contain; }
    `;
    doc.head.appendChild(style);

    // Containers
    const camDiv = doc.createElement("div");
    camDiv.id = "camera";
    const pdfDiv = doc.createElement("div");
    pdfDiv.id = "pdf";
    doc.body.appendChild(camDiv);
    doc.body.appendChild(pdfDiv);

    // Camera
    const video = doc.createElement("video");
    video.autoplay = true;
    video.playsInline = true;
    camDiv.appendChild(video);

    stopCamera();
    navigator.mediaDevices.getUserMedia({ video: true })
      .then(stream => {
        presenterStreamRef.current = stream;
        video.srcObject = stream;
      })
      .catch(() => console.warn("Camera not accessible"));

    // PDFViewer via React + PDFJS
    import("react-dom/client").then(({ createRoot }) => {
      pdfDiv.innerHTML = ""; // clear container
      const root = createRoot(pdfDiv);
      root.render(<PDFViewer ref={pdfViewerRef} file={pdfFile} scrollable />);
    });

    win.onbeforeunload = stopCamera;
  };

  // Keyboard nav in main page
  useEffect(() => {
    const handleKey = (e: KeyboardEvent) => {
      if (!presentationMode) {
        if (e.key === "ArrowLeft") prev();
        else if (e.key === "ArrowRight") next();
      } else {
        switch (e.key) {
          case "ArrowRight":
          case "ArrowDown":
            pdfViewerRef.current?.next();
            break;
          case "ArrowLeft":
          case "ArrowUp":
            pdfViewerRef.current?.prev();
            break;
          case "+":
          case "=":
            pdfViewerRef.current?.zoomIn();
            break;
          case "-":
          case "_":
            pdfViewerRef.current?.zoomOut();
            break;
        }
      }
    };
    window.addEventListener("keydown", handleKey);
    return () => window.removeEventListener("keydown", handleKey);
  }, [presentationMode, next, prev]);

  // Turn camera on/off depending on slide
  useEffect(() => {
    if (index === 2 && !presentationMode) setCameraActive(true);
    else setCameraActive(false);
  }, [index, presentationMode]);

  // Camera stream effect
  useEffect(() => {
    if (!cameraActive) {
      if (videoRef.current && videoRef.current.srcObject) {
        (videoRef.current.srcObject as MediaStream).getTracks().forEach(t => t.stop());
        videoRef.current.srcObject = null;
      }
      return;
    }

    navigator.mediaDevices.getUserMedia({ video: true })
      .then(stream => {
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
          videoRef.current.play();
        }
      })
      .catch(() => alert("Unable to access camera."));
  }, [cameraActive]);


  return (
    <main className="w-full h-screen flex flex-col bg-background relative">
      {presentationMode ? (
        <div className="w-full h-full flex flex-col items-center justify-center">
          <div className="w-full flex justify-end p-4">
            <button
              className="px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700 transition"
              onClick={() => {
                setPresentationMode(false);
                stopCamera();
                cameraWindowRef.current?.close();
              }}
            >
              Exit Presentation
            </button>
          </div>
          {pdfFile && <PDFViewer ref={pdfViewerRef} file={pdfFile} scrollable />}
        </div>
      ) : (
        <section className="w-full flex-1 relative overflow-hidden">
          <div
            className="flex transition-transform duration-300 ease-out h-full"
            style={{ width: `${slideCount * 100}%`, transform: `translateX(-${(index * 100) / slideCount}%)` }}
          >
            {SLIDES.map((s) => (
              <article key={s.id} className="flex-shrink-0 w-screen h-full flex flex-col justify-center items-center px-6">
                <h2 className="text-3xl sm:text-5xl font-semibold mb-6 text-center">{s.title}</h2>
                <p className="text-lg sm:text-xl text-center">{s.body}</p>

                {/* PDF Upload Slide */}
                {s.id === 1 && (
                  <div className="mt-8 flex flex-col items-center gap-4 w-full max-w-2xl mx-auto">
                    {!pdfFile ? (
                      <label className="flex flex-col items-center justify-center w-full h-72 border-4 border-dashed rounded-lg cursor-pointer hover:border-blue-500">
                        <span>Click to upload a PDF</span>
                        <input
                          ref={fileInputRef}
                          type="file"
                          accept="application/pdf"
                          className="hidden"
                          onChange={(e) => setPdfFile(e.target.files?.[0] ?? null)}
                        />
                      </label>
                    ) : (
                      <>
                        <div className="relative w-full max-w-2xl h-[400px] border rounded overflow-hidden flex justify-center items-center">
                          <PDFViewer ref={pdfViewerRef} file={pdfFile} scrollable={false} />
                          <button
                            onClick={deletePdf}
                            className="absolute top-2 right-2 bg-red-500 text-white px-2 py-1 rounded hover:bg-red-600 transition"
                          >
                            Remove PDF
                          </button>
                        </div>
                        <div className="flex gap-4 mt-4">
                          <button onClick={() => pdfViewerRef.current?.prev()} className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600 transition">Previous Page</button>
                          <button onClick={() => pdfViewerRef.current?.next()} className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600 transition">Next Page</button>
                        </div>
                      </>
                    )}
                  </div>
                )}

                {/* Gesture Slide */}
                {s.id === 2 && (
                  <div className="mt-10 flex flex-col items-center gap-6">
                    <div className="w-full max-w-md h-80 bg-black rounded-lg overflow-hidden border shadow flex items-center justify-center">
                      <video ref={videoRef} className="w-full h-full object-contain" autoPlay playsInline />
                    </div>
                    <p className="text-center text-sm text-gray-500">Make sure your hands are visible and well lit.</p>
                    <p className="text-center text-lg font-medium mt-4">Can we use your gestures to train our model to be more accurate?</p>
                    <div className="flex gap-6 mt-2">
                      <button
                        className="px-6 py-2 rounded-lg bg-gray-500 text-white font-semibold hover:bg-gray-600 transition"
                        onClick={() => { alert("Thanks for agreeing! Proceeding to next step."); next(); }}
                      >
                        Yes
                      </button>
                      <button
                        className="px-6 py-2 rounded-lg bg-gray-500 text-white font-semibold hover:bg-gray-600 transition"
                        onClick={() => { alert("No problem! Proceeding to next step."); next(); }}
                      >
                        No
                      </button>
                    </div>
                    <button
                      className="mt-4 text-sm underline text-gray-500 hover:text-gray-700"
                      onClick={next}
                    >
                      Skip
                    </button>
                  </div>
                )}


                {/* Begin Presentation Slide */}
                {s.id === 3 && (
                  <button
                    onClick={() => {
                      setPresentationMode(true);
                      openPresenterWindow();
                    }}
                  >
                    Begin
                  </button>
                )}
              </article>
            ))}
          </div>

          {/* Arrows */}
          {/* Previous Button */}
            <button
              aria-label="Previous step"
              onClick={prev}
              className="group absolute top-1/2 left-3 -translate-y-1/2 hidden sm:flex items-center justify-center 
                        rounded-full w-10 h-10 border bg-tertiary/50 border-tertiary/60 
                        hover:bg-blue-500 cursor-pointer transition-colors"
            >
              <ChevronLeft className="w-5 h-5 text-secondary-foreground group-hover:text-white transition-colors" />
            </button>

          {/* Next Button */}
            <button
              aria-label="Next step"
              onClick={next}
              disabled={index === 1 && !pdfFile} // disable if no PDF on slide 1
              className={`group absolute top-1/2 right-3 -translate-y-1/2 hidden sm:flex items-center justify-center 
                        rounded-full w-10 h-10 border transition-colors
                        ${
                          index === 1 && !pdfFile
                            ? "bg-gray-200 cursor-not-allowed opacity-50 border-gray-300"
                            : "bg-tertiary/50 border-tertiary/60 hover:bg-blue-500 hover:text-white cursor-pointer"
                        }`}
            >
              <ChevronRight className="w-5 h-5 text-secondary-foreground group-hover:text-white transition-colors" />
            </button>

          {/* Dots */}
          <div className="absolute bottom-6 left-0 w-full flex flex-col sm:flex-row items-center justify-center gap-4 px-6">
            <div className="flex items-center gap-2">
              {SLIDES.map((_, i) => {
                const isActive = i === index;
                const isBlocked = dotDisabled(i);
                return (
                  <button key={i} aria-label={`Step ${i + 1} of ${slideCount}`} aria-current={isActive ? "true" : "false"} onClick={() => !isBlocked && goTo(i)} disabled={isBlocked}
                    className={`rounded-full transition-all duration-300 ${isBlocked ? "w-2 h-2 bg-gray-300 cursor-not-allowed" : isActive ? "w-3 h-3 bg-gray-700" : "w-2 h-2 bg-gray-400 hover:bg-gray-500"}`} />
                );
              })}
            </div>
          </div>
        </section>
      )}
    </main>
  );
}


          