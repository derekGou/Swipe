"use client";

//import Image from "next/image";
//import {ArrowBigLeft } from "lucide-react"
import { Button } from "@/components/ui/button";
//npm run dev 

import React, { useCallback, useEffect, useRef, useState } from "react";
import Link from "next/link";
import { ChevronLeft, ChevronRight } from "lucide-react";

/**
 * WelcomeSlides.tsx
 *
 * Clean, accessible swipe-through welcome / getting-started UI.
 * - Touch & mouse swipe
 * - Keyboard navigation
 * - Clickable dots pager
 *
 * Styling uses your brand tokens (bg-primary, bg-primary-hover, bg-secondary-foreground, etc.)
 */

const SLIDES = [
  { 
    id: 0, 
    title: "Welcome to Swipe",
    body:
      "We are a blah blah blah, overview;",
  
  },
  {
    //have something that allows you to upload pdf 
    id: 1,
    title: "Upload a PDF",
    body:
      "Start by uploading a PDF in the viewer. Use the upload control to choose a file. This step prepares the document for gesture-controlled navigation.",
    action: (
      <button className="bg-primary text-white px-4 py-2 rounded">
        Upload PDF
      </button>
    ),
  },
  {
    //to start give a thumbs up S
    id: 2,
    title: "Navigate & Zoom",
    body:
      "Use gestures or the controls to go to the next/previous page, zoom in/out, and pan across the document. Try the slider or arrow controls if gestures are not available.",
  },
  {
    id: 3,
    title: "Connect Your Tracker",
    body:
      "Connect your gesture tracker (or use the built-in arrow keys) to send commands to the viewer. When ready, continue to the Viewer to try it out.",
  },
];

export default function WelcomeSlidesPage() {
  const [index, setIndex] = useState<number>(0); //updated ver of index
  const containerRef = useRef<HTMLDivElement | null>(null); //more complex 
  const slideCount = SLIDES.length;
  

  const clampIndex = useCallback(
    (i: number) => {
      if (i < 0) return 0;
      if (i >= slideCount) return slideCount - 1;
      return i;
    },
    [slideCount]
  );

  const goTo = useCallback((i: number) => {
    setIndex(clampIndex(i));
  }, [clampIndex]);

  const next = useCallback(() => {
    setIndex((prev) => clampIndex(prev + 1));
  }, [clampIndex]);

  const prev = useCallback(() => {
    setIndex((prev) => clampIndex(prev - 1));
  }, [clampIndex]);

  // keyboard navigation
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "ArrowLeft") {
        e.preventDefault();
        prev();
      } else if (e.key === "ArrowRight") {
        e.preventDefault();
        next();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [next, prev]);

  // small helper for dot aria label
  const dotLabel = (i: number) => `Step ${i + 1} of ${slideCount}`;

  return (
    <main className="min-h-screen bg-background flex items-center justify-center p-6">
      <section
        ref={containerRef}
        className="w-full max-w-4xl bg-tertiary/50 rounded-2xl border bg-white shadow-sm overflow-hidden"
        aria-roledescription="carousel"
        aria-label="Getting started steps"
      >
        {/* Top area: slide area */}
        <div className="overflow-hidden">
          {/* Slides container */}
          <div
            className="flex transition-transform duration-300 ease-out"
            style={{
              width: `${slideCount * 100}%`, //how wide all of the slides re 
              //slideCount --> numOfSlides
              //need 0, 100, 200
              // the total width is 300 
              transform: `translateX(-${(index * 100)}%)`,
            }}
          >
            {SLIDES.map((s) => (
              <article
                key={s.id}
                className="flex-shrink-0 w-full px-6 py-10 sm:py-3"
                //className="w-full flex-shrink-0 px-6 py-10 sm:py-14 flex flex-col items-center text-center"
                aria-roledescription="slide"
                aria-label={s.title}
              >
                <div className="max-w-2xl">
                  <h2 className="text-2xl sm:text-3xl font-semibold text-secondary-foreground mb-4">
                    {s.title}
                  </h2>
                  <p className="text-base sm:text-lg text-secondary-foreground/70 leading-relaxed">
                    {s.body}
                  </p>
                  {/*ADDED THE UPLOAD PDF BUTTON */}
                  {s.action && <div className="mt-6">{s.action}</div>}

                  {/* Optional visual placeholder */}
                  <div className="mt-8 mx-auto w-64 h-36 sm:w-80 sm:h-44 bg-tertiary rounded-lg border bg-tertiary/20 flex items-center justify-center text-sm text-secondary-foreground/70">
                    Visual placeholder
                  </div>
                </div>
              </article>
            ))}
          </div>

          {/* Prev / Next arrows - accessible buttons */}
          <button
            aria-label="Previous step"
            onClick={prev}
            className="absolute top-1/2 left-3 -translate-y-1/2 hidden sm:flex items-center justify-center rounded-full w-10 h-10 bg-tertiary/50 border border-tertiary/60 hover:bg-tertiary focus:outline-none"
          >
            <ChevronLeft className="w-5 h-5 text-secondary-foreground" />
          </button>

          <button
            aria-label="Next step"
            onClick={next}
            className="absolute top-1/2 right-3 -translate-y-1/2 hidden sm:flex items-center justify-center rounded-full w-10 h-10 bg-tertiary/50 border border-tertiary/60 hover:bg-tertiary focus:outline-none"
          >
            <ChevronRight className="w-5 h-5 text-secondary-foreground" />
          </button>
        </div>

        {/* Footer: dots + actions */}
        <div className="px-6 py-4 border-t border-tertiary/60 bg-background flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          {/* Dots */}
          <div className="flex flex-col sm:flex-row sm:items-center gap-3">
            {SLIDES.map((_, i) => (
              <button
                key={i}
                aria-label={dotLabel(i)}
                aria-current={i === index ? "true" : "false"}
                onClick={() => goTo(i)}
                className={`w-3 h-3 rounded-full focus:outline-none ring-1 ring-tertiary/60 ${
                  i === index ? "bg-primary" : "bg-tertiary/50"
                }`}
              />
            ))}
          </div>

          {/* Instruction + CTA */}
          <div className="flex flex-col sm:flex-row sm:items-center gap-3">
            {/* footer button "Getting Started*/}
            <div className="flex items-center gap-2">
              <Link href="/viewer" aria-label="Open viewer">
                <Button className="bg-primary hover:bg-primary-hover">
                  Get started
                </Button>
              </Link>

            </div>
          </div>
        </div>
      </section>
    </main>
  );
}

