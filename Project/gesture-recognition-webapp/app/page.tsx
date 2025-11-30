'use client';

import dynamic from 'next/dynamic';

const GestureDetector = dynamic(() => import('@/components/GestureDetectorSimple'), {
  ssr: false,
  loading: () => (
    <div className="w-full h-screen bg-gray-900 flex items-center justify-center">
      <div className="text-white text-xl">Loading Gesture Recognition...</div>
    </div>
  ),
});

export default function Home() {
  return <GestureDetector />;
}
