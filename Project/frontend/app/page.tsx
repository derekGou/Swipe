"use client";

import React, { useCallback, useEffect, useRef, useState } from "react";
import { ChevronLeft, ChevronRight } from "lucide-react";
import dynamic from "next/dynamic";
import type { PDFViewerHandle } from "../components/PDFViewer";

// Dynamic import to avoid SSR issues
const PDFViewer = dynamic<{ file: File; scrollable?: boolean; ref?: React.Ref<PDFViewerHandle> }>(
  () => import("../components/PDFViewer"),
  { ssr: false }
);

const SLIDES = [
  { id: 0, title: "Welcome to Swipe", body: "We are a blah blah blah, overview;", notes: "Introduce yourself." },
  { id: 1, title: "Upload a PDF", body: "Start by uploading a PDF in the viewer.", notes: "Check that the PDF is ready." },
  { id: 2, title: "To Start, Give a Thumbs Up!", body: "", notes: "Test your gestures here." },
  { id: 3, title: "Setup Complete", body: "Would you like to begin presentation?" },
];

export default function WelcomeSlidesPage() {
  const [index, setIndex] = useState<number>(0);
  const [pdfFile, setPdfFile] = useState<File | null>(null);
  const [presentationMode, setPresentationMode] = useState(false);
  const containerRef = useRef<HTMLDivElement | null>(null);
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const videoRef = useRef<HTMLVideoElement | null>(null);
  const [cameraActive, setCameraActive] = useState(false);

  const cameraWindowRef = useRef<Window | null>(null);
  const presenterStreamRef = useRef<MediaStream | null>(null);
  const pdfViewerRef = useRef<PDFViewerHandle | null>(null);

  const slideCount = SLIDES.length;
  const clampIndex = useCallback((i: number) => Math.max(0, Math.min(i, slideCount - 1)), [slideCount]);
  const dotDisabled = (targetIndex: number) => targetIndex > 1 && !pdfFile;

  const goTo = useCallback((i: number) => {
    if (i > 1 && !pdfFile) { alert("Please upload a PDF before continuing."); return; }
    setIndex(clampIndex(i));
  }, [clampIndex, pdfFile]);

  const next = useCallback(() => {
    const newIndex = clampIndex(index + 1);
    if (newIndex > 1 && !pdfFile) { alert("Please upload a PDF before continuing."); return; }
    setIndex(newIndex);
  }, [clampIndex, index, pdfFile]);

  const prev = useCallback(() => setIndex(clampIndex(index - 1)), [clampIndex]);

  // Keyboard navigation
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (!presentationMode) {
        if (e.key === "ArrowLeft") { e.preventDefault(); prev(); }
        else if (e.key === "ArrowRight") { e.preventDefault(); next(); }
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
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [presentationMode, next, prev]);

  // Main page camera
  useEffect(() => {
    if (index === 2 && !presentationMode) setCameraActive(true);
    else setCameraActive(false);
  }, [index, presentationMode]);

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

  const deletePdf = () => { setPdfFile(null); if (fileInputRef.current) fileInputRef.current.value = ""; };

  const stopCamera = () => {
    if (videoRef.current && videoRef.current.srcObject) {
      (videoRef.current.srcObject as MediaStream).getTracks().forEach(t => t.stop());
      videoRef.current.srcObject = null;
    }
    if (presenterStreamRef.current) {
      presenterStreamRef.current.getTracks().forEach(t => t.stop());
      presenterStreamRef.current = null;
    }
  };

  // Open presenter window with synced PDF + camera
  const openPresenterWindow = () => {
  if (!pdfFile) return;

  if (cameraWindowRef.current && !cameraWindowRef.current.closed) {
    cameraWindowRef.current.focus();
    return;
  }

  const win = window.open("", "PresenterWindow", "width=800,height=1000,resizable,scrollbars=no");
  if (!win) return;
  cameraWindowRef.current = win;

  win.document.body.style.margin = "0";
  win.document.body.style.display = "flex";
  win.document.body.style.flexDirection = "column";
  win.document.body.style.height = "100vh";
  win.document.body.style.background = "#000";

  // Camera
  const videoEl = win.document.createElement("video");
  videoEl.autoplay = true;
  videoEl.playsInline = true;
  videoEl.style.width = "100%";
  videoEl.style.height = "300px";
  videoEl.style.objectFit = "cover";
  win.document.body.appendChild(videoEl);

  // PDF
  const iframe = win.document.createElement("iframe");
  iframe.src = URL.createObjectURL(pdfFile);
  iframe.style.flex = "1";
  iframe.style.width = "100%";
  iframe.style.border = "none";
  win.document.body.appendChild(iframe);

  // Start camera
  stopCamera();
  navigator.mediaDevices.getUserMedia({ video: true })
    .then(stream => { presenterStreamRef.current = stream; videoEl.srcObject = stream; })
    .catch(() => alert("Unable to access camera in pop-up"));

  win.onbeforeunload = () => stopCamera();
  };


  return (
    <main className="w-full h-screen flex flex-col bg-background relative">
      {presentationMode ? (
        <div className="w-full h-full flex flex-col items-center justify-center">
          <div className="w-full flex justify-end p-4">
            <button
              className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition"
              onClick={() => {
                setPresentationMode(false);
                setCameraActive(false);
                if (cameraWindowRef.current && !cameraWindowRef.current.closed) cameraWindowRef.current.close();
                stopCamera();
              }}
            >
              Exit Presentation
            </button>
          </div>
          {pdfFile && (
            <div className="w-full h-full p-4">
              <PDFViewer ref={pdfViewerRef} file={pdfFile} scrollable />
            </div>
          )}
        </div>
      ) : (
        <section ref={containerRef} className="w-full flex-1 relative overflow-hidden" aria-roledescription="carousel" aria-label="Getting started steps">
          <div className="flex transition-transform duration-300 ease-out h-full" style={{ width: `${slideCount * 100}%`, transform: `translateX(-${(index * 100) / slideCount}%)` }}>
            {SLIDES.map((s) => (
              <article key={s.id} className="flex-shrink-0 w-screen h-full flex flex-col justify-center items-center px-6" aria-roledescription="slide" aria-label={s.title}>
                <div className="max-w-4xl w-full">
                  <h2 className="text-3xl sm:text-5xl font-semibold mb-6 text-center">{s.title}</h2>
                  <p className="text-lg sm:text-xl text-secondary-foreground/70 leading-relaxed text-center">{s.body}</p>

                  {s.id === 1 && (
                    <div className="mt-8 flex flex-col sm:flex-row gap-8 justify-center items-start">
                      <div className="flex items-center gap-2 flex-1">
                        <div className="relative flex-1">
                          <div className="border p-2 rounded w-full flex items-center bg-white">
                            {pdfFile ? <span className="truncate">{pdfFile.name}</span> : <span className="text-gray-400">Upload a PDF</span>}
                          </div>
                          <input ref={fileInputRef} type="file" accept="application/pdf" onChange={(e) => setPdfFile(e.target.files?.[0] ?? null)} className="absolute inset-0 w-full h-full opacity-0 cursor-pointer rounded" />
                        </div>
                        {pdfFile && <button type="button" onClick={deletePdf} className="w-6 h-6 flex items-center justify-center rounded-full bg-gray-200 hover:bg-red-500 text-gray-600 hover:text-white text-sm font-bold flex-shrink-0" aria-label="Delete PDF">×</button>}
                      </div>

                      {pdfFile && (
                        <div className="flex-1 border rounded h-80 sm:h-64 overflow-hidden">
                          <iframe src={URL.createObjectURL(pdfFile)} title="PDF Preview" className="w-full h-full" />
                        </div>
                      )}
                    </div>
                  )}

                  {s.id === 2 && (
                    <div className="mt-10 flex flex-col items-center gap-6">
                      <div className="w-64 h-48 bg-black rounded-lg overflow-hidden border shadow">
                        <video ref={videoRef} className="w-full h-full object-cover" autoPlay playsInline />
                      </div>
                      <p className="text-center text-sm text-gray-500">Make sure your hands are visible and well lit.</p>
                      <p className="text-center text-lg font-medium mt-4">Can we use your gestures to train our model to be more accurate?</p>
                      <div className="flex gap-6 mt-2">
                        <button className="px-6 py-2 rounded-lg bg-gray-500 text-white font-semibold hover:bg-gray-600 transition" onClick={() => { alert("Thanks for agreeing! Proceeding to next step."); next(); }}>Yes</button>
                        <button className="px-6 py-2 rounded-lg bg-gray-500 text-white font-semibold hover:bg-gray-600 transition" onClick={() => { alert("No problem! Proceeding to next step."); next(); }}>No</button>
                      </div>
                      <button className="mt-4 text-sm underline text-gray-500 hover:text-gray-700" onClick={next}>Skip</button>
                    </div>
                  )}

                  {s.id === 3 && (
                    <div className="mt-10 flex flex-col items-center gap-6">
                      <button
                        onClick={() => {
                          // Update main presentation mode after pop-up is open
                          setPresentationMode(true);
                          openPresenterWindow();  
                        }}
                      >
                        Begin
                      </button>


                    </div>
                  )}
                </div>
              </article>
            ))}
          </div>

          {/* Arrows */}
          <button aria-label="Previous step" onClick={prev} className="absolute top-1/2 left-3 -translate-y-1/2 hidden sm:flex items-center justify-center rounded-full w-10 h-10 bg-tertiary/50 border border-tertiary/60 hover:bg-tertiary"><ChevronLeft className="w-5 h-5 text-secondary-foreground" /></button>
          <button aria-label="Next step" onClick={next} disabled={index === 1 && !pdfFile} className={`absolute top-1/2 right-3 -translate-y-1/2 hidden sm:flex items-center justify-center rounded-full w-10 h-10 border ${index === 1 && !pdfFile ? "bg-gray-200 cursor-not-allowed opacity-50" : "bg-tertiary/50 border-tertiary/60 hover:bg-tertiary"}`}><ChevronRight className="w-5 h-5 text-secondary-foreground" /></button>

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
