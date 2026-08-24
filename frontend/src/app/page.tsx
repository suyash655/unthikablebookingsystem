"use client";
import { motion, useInView } from "framer-motion";
import { useRef } from "react";
import Link from "next/link";
import Button from "@/components/ui/Button";
import CornerBracket from "@/components/ui/CornerBracket";
import StickyNote from "@/components/ui/StickyNote";
import VenueMarquee from "@/components/VenueMarquee";
import Terminal from "@/components/Terminal";
import FocusCarousel from "@/components/FocusCarousel";
import NumbersBand from "@/components/NumbersBand";
import EventsPreview from "@/components/EventsPreview";

export default function HomePage() {
  return (
    <div className="min-h-screen">
      {/* Hero Section */}
      <HeroSection />
      
      {/* Featured Rail */}
      <FeaturedRail />
      
      {/* The Bench - Live Seat Map Demo */}
      <TheBench />
      
      {/* Terminal Section */}
      <Terminal />
      
      {/* Focus Carousel */}
      <FocusCarousel />
      
      {/* Numbers Band */}
      <NumbersBand />
      
      {/* Events Preview */}
      <EventsPreview />
    </div>
  );
}

function HeroSection() {
  const ref = useRef(null);
  const inView = useInView(ref, { once: true, margin: "-100px" });

  return (
    <section ref={ref} className="relative px-6 py-24 lg:py-32 overflow-hidden bg-gradient-to-br from-gray-900 via-gray-800 to-gray-900">
      {/* Background decoration */}
      <div className="absolute inset-0 opacity-10">
        <div className="absolute top-0 left-1/4 w-96 h-96 bg-[#E8A33B] rounded-full blur-3xl" />
        <div className="absolute bottom-0 right-1/4 w-96 h-96 bg-blue-500 rounded-full blur-3xl" />
      </div>
      
      <div className="max-w-7xl mx-auto grid lg:grid-cols-2 gap-12 lg:gap-16 items-center relative z-10">
        {/* Left - Headlines */}
        <motion.div
          initial={{ opacity: 0, y: 24 }}
          animate={inView ? { opacity: 1, y: 0 } : {}}
          transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
          className="space-y-6"
        >
          <h1 className="text-4xl lg:text-6xl xl:text-7xl font-bold leading-tight">
            <span className="text-white">Book movies, concerts,</span>
            <br />
            <span className="bg-gradient-to-r from-[#E8A33B] to-[#D4921F] bg-clip-text text-transparent">
              and zero-oversell seats.
            </span>
          </h1>
          
          <p className="text-xl text-gray-300 leading-relaxed max-w-xl">
            Distributed holds, strict concurrency and live seat maps — every seat sold exactly once, even at peak load.
          </p>
          
          <div className="flex flex-col sm:flex-row gap-4 pt-4">
            <Link href="/events">
              <Button variant="primary" arrow className="w-full sm:w-auto text-lg px-8 py-4">
                Browse events
              </Button>
            </Link>
            <Button variant="outline" className="w-full sm:w-auto text-lg px-8 py-4 bg-white/10 text-white border-white/20 hover:bg-white/20">
              How it works
            </Button>
          </div>
          
          {/* Stats */}
          <div className="flex gap-8 pt-8">
            <div>
              <div className="text-3xl font-bold text-[#E8A33B]">100%</div>
              <div className="text-sm text-gray-400">Accurate</div>
            </div>
            <div>
              <div className="text-3xl font-bold text-[#E8A33B]">0</div>
              <div className="text-sm text-gray-400">Oversells</div>
            </div>
            <div>
              <div className="text-3xl font-bold text-[#E8A33B]">Live</div>
              <div className="text-sm text-gray-400">Updates</div>
            </div>
          </div>
        </motion.div>

        {/* Right - Feature highlights */}
        <motion.div
          initial={{ opacity: 0, y: 24 }}
          animate={inView ? { opacity: 1, y: 0 } : {}}
          transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1], delay: 0.1 }}
          className="space-y-4"
        >
          <div className="bg-white/10 backdrop-blur-md border border-white/20 rounded-2xl p-6">
            <div className="text-3xl mb-3">⏱️</div>
            <h3 className="text-white font-semibold text-lg mb-2">Smart Hold System</h3>
            <p className="text-gray-300 text-sm">
              Seats are held for 5 minutes. Every released seat is instantly available for others.
            </p>
          </div>
          
          <div className="bg-white/10 backdrop-blur-md border border-white/20 rounded-2xl p-6">
            <div className="text-3xl mb-3">🎯</div>
            <h3 className="text-white font-semibold text-lg mb-2">Waitlist Cascade</h3>
            <p className="text-gray-300 text-sm">
              Sold out? Join the waitlist — offers cascade automatically when seats open up.
            </p>
          </div>
          
          <div className="bg-white/10 backdrop-blur-md border border-white/20 rounded-2xl p-6">
            <div className="text-3xl mb-3">🔒</div>
            <h3 className="text-white font-semibold text-lg mb-2">Zero Overselling</h3>
            <p className="text-gray-300 text-sm">
              Distributed locks and database constraints guarantee each seat sells only once.
            </p>
          </div>
        </motion.div>
      </div>
    </section>
  );
}

function FeaturedRail() {
  const ref = useRef(null);
  const inView = useInView(ref, { once: true, margin: "-50px" });

  return (
    <section ref={ref} className="px-6 py-16 border-t border-gray-200 bg-white">
      <div className="max-w-7xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 24 }}
          animate={inView ? { opacity: 1, y: 0 } : {}}
          transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
          className="flex items-start justify-between mb-8"
        >
          <div>
            <div className="font-mono text-[#E8A33B] mb-2 text-sm font-bold">01</div>
            <h2 className="text-2xl lg:text-4xl font-bold text-gray-900">
              Neon Pulse World Tour
            </h2>
            <p className="text-gray-600 mt-2 font-medium">Concert · Arena</p>
          </div>
          
          <div className="font-mono text-right text-gray-500 text-sm font-semibold">
            NEXT EVENTS
          </div>
        </motion.div>
        
        <VenueMarquee />
      </div>
    </section>
  );
}

function TheBench() {
  const ref = useRef(null);
  const inView = useInView(ref, { once: true, margin: "-50px" });

  return (
    <section ref={ref} className="px-6 py-16 bg-white">
      <div className="max-w-7xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 24 }}
          animate={inView ? { opacity: 1, y: 0 } : {}}
          transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
          className="bg-white border border-gray-200 rounded-xl shadow-lg overflow-hidden"
        >
          {/* Window Bar */}
          <div className="flex items-center gap-3 px-4 h-12 bg-[#E8A33B] border-b border-gray-200">
            <div className="flex gap-2">
              {[0, 1, 2].map((i) => (
                <motion.div
                  key={i}
                  className="w-3 h-3 bg-[#D4921F] border border-gray-800 rounded"
                  animate={{ opacity: [1, 0.4, 1] }}
                  transition={{ duration: 2, repeat: Infinity, delay: i * 0.3 }}
                />
              ))}
            </div>
            <span className="font-mono text-gray-900 flex-1 text-sm font-bold">
              BOOKING / NEON PULSE / SEAT MAP
            </span>
            <span className="font-mono text-gray-900 flex items-center gap-2 text-sm font-bold">
              <motion.span 
                className="w-2 h-2 bg-gray-900 rounded"
                animate={{ opacity: [1, 0.3, 1] }}
                transition={{ duration: 1.5, repeat: Infinity }}
              />
              LIVE
            </span>
          </div>

          {/* Demo Content */}
          <div className="p-8 space-y-6 bg-gray-50">
            <div className="text-center">
              <p className="text-gray-700 mb-4 font-medium text-lg">
                Live seat map demo — real-time hold conflicts, waitlist cascade, WebSocket updates.
              </p>
              <Button variant="primary" arrow>
                <Link href="/events">Try Live Booking</Link>
              </Button>
            </div>
            
            {/* Placeholder grid */}
            <div className="grid grid-cols-8 gap-2 max-w-md mx-auto">
              {Array.from({ length: 32 }).map((_, i) => (
                <div 
                  key={i} 
                  className="w-6 h-6 bg-white border-2 border-gray-300 rounded hover:border-[#E8A33B] hover:bg-[#E8A33B] transition-colors cursor-pointer"
                />
              ))}
            </div>
          </div>
        </motion.div>
      </div>
    </section>
  );
}