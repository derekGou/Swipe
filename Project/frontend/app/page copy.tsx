// "use client";

// import React, { useCallback, useEffect, useRef, useState } from "react";
// import { ChevronLeft, ChevronRight } from "lucide-react";
// import dynamic from "next/dynamic";
// import type { PDFViewerHandle } from "../components/PDFViewertemp";
// import ReactDOM from "react-dom"; 

// // Dynamic import to avoid SSR issues
// const PDFViewer = dynamic<{ file: File; scrollable?: boolean; ref?: React.Ref<PDFViewerHandle> }>(
//   () => import("../components/PDFViewertemp"),
//   { ssr: false }
// );

// const SLIDES = [
//   { id: 0, title: "Welcome to Swipe", body: "We are a blah blah blah, overview;", notes: "Introduce yourself." },
//   { id: 1, title: "Upload a PDF", body: "Start by uploading a PDF in the viewer.", notes: "Check that the PDF is ready." },
//   { id: 2, title: "To Start, Give a Thumbs Up!", body: "", notes: "Test your gestures here." },
//   { id: 3, title: "Setup Complete", body: "Would you like to begin presentation?" },
// ];

// export default function WelcomeSlidesPage() {
//   const [index, setIndex] = useState<number>(0);
//   const [pdfFile, setPdfFile] = useState<File | null>(null);
//   const [presentationMode, setPresentationMode] = useState(false);
//   const containerRef = useRef<HTMLDivElement | null>(null);
//   const fileInputRef = useRef<HTMLInputElement | null>(null);

//   const videoRef = useRef<HTMLVideoElement | null>(null);
//   const [cameraActive, setCameraActive] = useState(false);

//   const cameraWindowRef = useRef<Window | null>(null);
//   const presenterStreamRef = useRef<MediaStream | null>(null);
//   const pdfViewerRef = useRef<PDFViewerHandle | null>(null);

//   const slideCount = SLIDES.length;
//   const clampIndex = useCallback((i: number) => Math.max(0, Math.min(i, slideCount - 1)), [slideCount]);
//   const dotDisabled = (targetIndex: number) => targetIndex > 1 && !pdfFile;

//   const goTo = useCallback((i: number) => {
//     if (i > 1 && !pdfFile) { alert("Please upload a PDF before continuing."); return; }
//     setIndex(clampIndex(i));
//   }, [clampIndex, pdfFile]);

//   const next = useCallback(() => {
//     const newIndex = clampIndex(index + 1);
//     if (newIndex > 1 && !pdfFile) { alert("Please upload a PDF before continuing."); return; }
//     setIndex(newIndex);
//   }, [clampIndex, index, pdfFile]);

  
//   const prev = useCallback(() => {
//     setIndex((currentIndex) => clampIndex(currentIndex - 1));
//   }, [clampIndex]);

//   // Keyboard navigation
//   useEffect(() => {
//     const onKey = (e: KeyboardEvent) => {
//       if (!presentationMode) {
//         if (e.key === "ArrowLeft") { e.preventDefault(); prev(); }
//         else if (e.key === "ArrowRight") { e.preventDefault(); next(); }
//       } else {
//         switch (e.key) {
//           case "ArrowRight":
//           case "ArrowDown":
//             pdfViewerRef.current?.next();
//             break;
//           case "ArrowLeft":
//           case "ArrowUp":
//             pdfViewerRef.current?.prev();
//             break;
//           case "+":
//           case "=":
//             pdfViewerRef.current?.zoomIn();
//             break;
//           case "-":
//           case "_":
//             pdfViewerRef.current?.zoomOut();
//             break;
//         }
//       }
//     };
//     window.addEventListener("keydown", onKey);
//     return () => window.removeEventListener("keydown", onKey);
//   }, [presentationMode, next, prev]);

//   // Main page camera
//   useEffect(() => {
//     if (index === 2 && !presentationMode) setCameraActive(true);
//     else setCameraActive(false);
//   }, [index, presentationMode]);

//   useEffect(() => {
//     if (!cameraActive) {
//       if (videoRef.current && videoRef.current.srcObject) {
//         (videoRef.current.srcObject as MediaStream).getTracks().forEach(t => t.stop());
//         videoRef.current.srcObject = null;
//       }
//       return;
//     }

//     navigator.mediaDevices.getUserMedia({ video: true })
//       .then(stream => {
//         if (videoRef.current) {
//           videoRef.current.srcObject = stream;
//           videoRef.current.play();
//         }
//       })
//       .catch(() => alert("Unable to access camera."));
//   }, [cameraActive]);

//   const deletePdf = () => { setPdfFile(null); if (fileInputRef.current) fileInputRef.current.value = ""; };

//   const stopCamera = () => {
//     if (videoRef.current && videoRef.current.srcObject) {
//       (videoRef.current.srcObject as MediaStream).getTracks().forEach(t => t.stop());
//       videoRef.current.srcObject = null;
//     }
//     if (presenterStreamRef.current) {
//       presenterStreamRef.current.getTracks().forEach(t => t.stop());
//       presenterStreamRef.current = null;
//     }
//   };

//   // Open presenter window with synced PDF + camera
  

//   const openPresenterWindow = () => {
//     if (!pdfFile) return;

//     // Avoid reopening
//     if (cameraWindowRef.current && !cameraWindowRef.current.closed) {
//       cameraWindowRef.current.focus();
//       return;
//     }

//     const win = window.open("", "PresenterWindow", "width=1200,height=800,resizable,scrollbars=no");
//     if (!win) return;
//     cameraWindowRef.current = win;

//     // Reset body
//     win.document.body.innerHTML = "";
//     win.document.body.style.margin = "0";
//     win.document.body.style.height = "100vh";
//     win.document.body.style.background = "#000";
//     win.document.body.style.display = "flex";
//     win.document.body.style.flexDirection = "row"; // Camera + PDF side by side

//     // Camera container
//     const cameraContainer = win.document.createElement("div");
//     cameraContainer.style.flex = "1";
//     cameraContainer.style.display = "flex";
//     cameraContainer.style.alignItems = "center";
//     cameraContainer.style.justifyContent = "center";
//     cameraContainer.style.background = "#111";
//     cameraContainer.style.padding = "10px";

//     const videoEl = win.document.createElement("video");
//     videoEl.autoplay = true;
//     videoEl.playsInline = true;
//     videoEl.style.width = "100%";
//     videoEl.style.height = "100%";
//     videoEl.style.objectFit = "contain"; // full camera feed without cropping
//     cameraContainer.appendChild(videoEl);

//     win.document.body.appendChild(cameraContainer);

//     // PDF container
//     const pdfContainer = win.document.createElement("div");
//     pdfContainer.style.flex = "2";
//     pdfContainer.style.display = "flex";
//     pdfContainer.style.alignItems = "center";
//     pdfContainer.style.justifyContent = "center";
//     pdfContainer.style.background = "#222";
//     pdfContainer.style.padding = "10px";

//     const pdfDiv = win.document.createElement("div");
//     pdfDiv.id = "pdf-root";
//     pdfDiv.style.width = "100%";
//     pdfDiv.style.height = "100%";
//     pdfDiv.style.display = "flex";
//     pdfDiv.style.alignItems = "center";
//     pdfDiv.style.justifyContent = "center";
//     pdfContainer.appendChild(pdfDiv);

//     win.document.body.appendChild(pdfContainer);

//     //Render PDFViewer inside popup using React
//     import("react-dom/client").then(ReactDOMClient => {
//       import("../components/Viewer").then(PDFViewerModule => {
//         const root = ReactDOMClient.createRoot(pdfDiv);
//         root.render(
//           <PDFViewerModule.default file={pdfFile} scrollable={false} />
//         );
//       });
//     });

//     // Start camera
//     stopCamera();
//     navigator.mediaDevices.getUserMedia({ video: true })
//       .then(stream => {
//         presenterStreamRef.current = stream;
//         videoEl.srcObject = stream;
//       })
//       .catch(() => alert("Unable to access camera in pop-up"));

//     // Cleanup on close
//     win.onbeforeunload = () => stopCamera();
//   };













//   return (
//     <main className="w-full h-screen flex flex-col bg-background relative">
//       {presentationMode ? (
//         <div className="w-full h-full flex flex-col items-center justify-center">
//           <div className="w-full flex justify-end p-4">
//             <button
//               className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition"
//               onClick={() => {
//                 setPresentationMode(false);
//                 setCameraActive(false);
//                 if (cameraWindowRef.current && !cameraWindowRef.current.closed) cameraWindowRef.current.close();
//                 stopCamera();
//               }}
//             >
//               Exit Presentation
//             </button>
//           </div>
//           {pdfFile && (
//             <div className="w-full h-full p-4">
//               <PDFViewer ref={pdfViewerRef} file={pdfFile} scrollable />
//             </div>
//           )}
//         </div>
//       ) : (
//         <section ref={containerRef} className="w-full flex-1 relative overflow-hidden" aria-roledescription="carousel" aria-label="Getting started steps">
//           <div className="flex transition-transform duration-300 ease-out h-full" style={{ width: `${slideCount * 100}%`, transform: `translateX(-${(index * 100) / slideCount}%)` }}>
//             {SLIDES.map((s) => (
//               <article key={s.id} className="flex-shrink-0 w-screen h-full flex flex-col justify-center items-center px-6" aria-roledescription="slide" aria-label={s.title}>
//                 <div className="max-w-4xl w-full">
//                   <h2 className="text-3xl sm:text-5xl font-semibold mb-6 text-center">{s.title}</h2>
//                   <p className="text-lg sm:text-xl text-secondary-foreground/70 leading-relaxed text-center">{s.body}</p>

                  

//                   {/* {s.id === 1 && (
//                     <div className="mt-8 flex flex-col items-center justify-center gap-6 w-full max-w-3xl mx-auto">
//                       {!pdfFile ? (
//                         <label 
//                           htmlFor="pdf-upload"
//                           className="flex flex-col items-center justify-center w-full h-96 border-4 border-dashed border-gray-400 rounded-lg cursor-pointer hover:border-blue-500 transition-colors"
//                         >
//                           <svg xmlns="http://www.w3.org/2000/svg" className="h-12 w-12 text-gray-400 mb-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
//                             <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v2a2 2 0 002 2h12a2 2 0 002-2v-2M12 12v8M8 16l4-4 4 4" />
//                           </svg>
//                           <span className="text-gray-500 text-lg">Click to upload a PDF</span>
//                           <input
//                             id="pdf-upload"
//                             type="file"
//                             accept="application/pdf"
//                             className="hidden"
//                             onChange={(e) => setPdfFile(e.target.files?.[0] ?? null)}
//                           />
//                         </label>
//                       ) : (
//                         <div className="relative w-full h-96 border rounded-lg overflow-hidden flex justify-center items-center">
//                           <PDFViewer file={pdfFile} scrollable={false} />
//                           <button
//                             onClick={deletePdf}
//                             className="absolute top-2 right-2 bg-red-500 text-white px-2 py-1 rounded hover:bg-red-600 transition"
//                           >
//                             Remove PDF
//                           </button>
//                         </div>
//                       )}
//                     </div>
//                   )} */}
//                   {s.id === 1 && (
//                     <div className="mt-8 flex flex-col items-center justify-center gap-4 w-full max-w-2xl mx-auto">
//                       {!pdfFile ? (
//                         <label
//                           htmlFor="pdf-upload"
//                           className="flex flex-col items-center justify-center w-full h-72 border-4 border-dashed border-gray-400 rounded-lg cursor-pointer hover:border-blue-500 transition-colors"
//                         >
//                           <svg
//                             xmlns="http://www.w3.org/2000/svg"
//                             className="h-12 w-12 text-gray-400 mb-4"
//                             fill="none"
//                             viewBox="0 0 24 24"
//                             stroke="currentColor"
//                           >
//                             <path
//                               strokeLinecap="round"
//                               strokeLinejoin="round"
//                               strokeWidth={2}
//                               d="M4 16v2a2 2 0 002 2h12a2 2 0 002-2v-2M12 12v8M8 16l4-4 4 4"
//                             />
//                           </svg>
//                           <span className="text-gray-500 text-lg">Click to upload a PDF</span>
//                           <input
//                             id="pdf-upload"
//                             type="file"
//                             accept="application/pdf"
//                             className="hidden"
//                             onChange={(e) => setPdfFile(e.target.files?.[0] ?? null)}
//                           />
//                         </label>
//                       ) : (
//                         <>
//                           <div className="relative w-full max-w-2xl h-[400px] border rounded-lg overflow-hidden flex justify-center items-center">
//                             <PDFViewer ref={pdfViewerRef} file={pdfFile} scrollable={false} />
//                             <button
//                               onClick={deletePdf}
//                               className="absolute top-2 right-2 bg-red-500 text-white px-2 py-1 rounded hover:bg-red-600 transition"
//                             >
//                               Remove PDF
//                             </button>
//                           </div>

//                           <div className="flex gap-4 mt-4">
//                             <button
//                               onClick={() => pdfViewerRef.current?.prev()}
//                               className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600 transition"
//                             >
//                               Previous Page
//                             </button>
//                             <button
//                               onClick={() => pdfViewerRef.current?.next()}
//                               className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600 transition"
//                             >
//                               Next Page
//                             </button>
//                           </div>
//                         </>
//                       )}
//                     </div>
//                   )}


                  




//                   {s.id === 2 && (
//                     <div className="mt-10 flex flex-col items-center gap-6">
//                       {/*<div className="w-64 h-48 bg-black rounded-lg overflow-hidden border shadow">*/}
//                       <div className="w-160 h-96 bg-black rounded-lg overflow-hidden border shadow">
//                         <video ref={videoRef} className="w-full h-full object-cover" autoPlay playsInline />
//                       </div>
                      
//                       <p className="text-center text-sm text-gray-500">Make sure your hands are visible and well lit.</p>
//                       <p className="text-center text-lg font-gray-3">Can we use your gestures to train our model to be more accurate?</p>
//                       <div className="flex gap-6 mt-2">
//                         <button className="px-6 py-2 rounded-lg bg-gray-500 text-white font-semibold hover:bg-gray-600 transition" onClick={() => { alert("Thanks for agreeing! Proceeding to next step."); next(); }}>Yes</button>
//                         <button className="px-6 py-2 rounded-lg bg-gray-500 text-white font-semibold hover:bg-gray-600 transition" onClick={() => { alert("No problem! Proceeding to next step."); next(); }}>No</button>
//                       </div>
//                       <button className="mt-4 text-sm underline text-gray-500 hover:text-gray-700" onClick={next}>Skip</button>
//                     </div>
//                   )}

//                   {s.id === 3 && (
//                     <div className="mt-10 flex flex-col items-center gap-6">
//                       <button
//                         onClick={() => {
//                           // Update main presentation mode after pop-up is open
//                           setPresentationMode(true);
//                           openPresenterWindow();  
//                         }}
//                       >
//                         Begin
//                       </button>


//                     </div>
//                   )}
//                 </div>
//               </article>
//             ))}
//           </div>

//           {/* Arrows */}
//           {/* Previous Button */}
//           <button
//             aria-label="Previous step"
//             onClick={prev}
//             className="group absolute top-1/2 left-3 -translate-y-1/2 hidden sm:flex items-center justify-center 
//                       rounded-full w-10 h-10 border bg-tertiary/50 border-tertiary/60 
//                       hover:bg-blue-500 cursor-pointer transition-colors"
//           >
//             <ChevronLeft className="w-5 h-5 text-secondary-foreground group-hover:text-white transition-colors" />
//           </button>

//           {/* Next Button */}
//           <button
//             aria-label="Next step"
//             onClick={next}
//             disabled={index === 1 && !pdfFile} // disable if no PDF on slide 1
//             className={`group absolute top-1/2 right-3 -translate-y-1/2 hidden sm:flex items-center justify-center 
//                       rounded-full w-10 h-10 border transition-colors
//                       ${
//                         index === 1 && !pdfFile
//                           ? "bg-gray-200 cursor-not-allowed opacity-50 border-gray-300"
//                           : "bg-tertiary/50 border-tertiary/60 hover:bg-blue-500 hover:text-white cursor-pointer"
//                       }`}
//           >
//             <ChevronRight className="w-5 h-5 text-secondary-foreground group-hover:text-white transition-colors" />
//           </button>




//           {/* Dots */}
//           <div className="absolute bottom-6 left-0 w-full flex flex-col sm:flex-row items-center justify-center gap-4 px-6">
//             <div className="flex items-center gap-2">
//               {SLIDES.map((_, i) => {
//                 const isActive = i === index;
//                 const isBlocked = dotDisabled(i);
//                 return (
//                   <button key={i} aria-label={`Step ${i + 1} of ${slideCount}`} aria-current={isActive ? "true" : "false"} onClick={() => !isBlocked && goTo(i)} disabled={isBlocked}
//                     className={`rounded-full transition-all duration-300 ${isBlocked ? "w-2 h-2 bg-gray-300 cursor-not-allowed" : isActive ? "w-3 h-3 bg-gray-700" : "w-2 h-2 bg-gray-400 hover:bg-gray-500"}`} />
//                 );
//               })}
//             </div>
//           </div>
//         </section>
//       )}
//     </main>
//   );
// }
