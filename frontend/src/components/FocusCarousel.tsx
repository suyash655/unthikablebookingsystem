"use client";
import { useState, useRef } from "react";
import { motion, useInView } from "framer-motion";
import Button from "./ui/Button";

const SLIDES = [
  {
    title: "Movies",
    meta: "120+ VENUES",
    description: "IMAX theaters, indie screens, drive-ins — every seat precisely mapped with real-time availability.",
  },
  {
    title: "Concerts", 
    meta: "80+ ARENAS",
    description: "Amphitheaters to intimate venues — distributed holds prevent double-booking at scale.",
  },
  {
    title: "Festivals",
    meta: "15+ GROUNDS", 
    description: "Multi-stage outdoor events — waitlist cascade ensures no empty seats when demand shifts.",
  },
];

export default function FocusCarousel() {
  const ref = useRef(null);
  const inView = useInView(ref, { once: true, margin: "-100px" });
  const [currentSlide, setCurrentSlide] = useState(0);

  const nextSlide = () => {
    setCurrentSlide((prev) => (prev + 1) % SLIDES.length);
  };

  const prevSlide = () => {
    setCurrentSlide((prev) => (prev - 1 + SLIDES.length) % SLIDES.length);
  };

  return (
    <section ref={ref} className="px-6 py-16 border-t border-[var(--line)]">
      <div className="max-w-7xl mx-auto">
        <motion.h2
          initial={{ opacity: 0, y: 24 }}
          animate={inView ? { opacity: 1, y: 0 } : {}}
          transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
          className="text-3xl lg:text-5xl font-bold text-center mb-16"
        >
          <span className="text-[var(--ink)]">Built primarily for</span>
          <br />
          <span className="text-[var(--muted)]">live nights.</span>
        </motion.h2>

        <div className="grid lg:grid-cols-2 gap-12 items-center">
          {/* Left - Isometric illustration placeholder */}
          <motion.div
            initial={{ opacity: 0, x: -24 }}
            animate={inView ? { opacity: 1, x: 0 } : {}}
            transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1], delay: 0.1 }}
            className="bg-[var(--panel)] border border-[var(--line)] rounded-[2px] p-8 aspect-square flex items-center justify-center"
          >
            <div className="text-center space-y-4">
              <div className="text-6xl">🎭</div>
              <div className="mono text-[var(--ink-soft)] text-xs">
                1440 · 12 COL
              </div>
            </div>
          </motion.div>

          {/* Right - Slide content */}
          <motion.div
            initial={{ opacity: 0, x: 24 }}
            animate={inView ? { opacity: 1, x: 0 } : {}}
            transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1], delay: 0.2 }}
            className="space-y-6"
          >
            <div className="mono text-[var(--accent)] text-xs">
              {SLIDES[currentSlide].meta}
            </div>
            
            <motion.h3 
              key={currentSlide}
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              className="text-2xl lg:text-3xl font-bold text-[var(--ink)]"
            >
              {SLIDES[currentSlide].title}
            </motion.h3>
            
            <motion.p
              key={`${currentSlide}-desc`}
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
              className="text-[var(--ink-soft)] leading-relaxed"
            >
              {SLIDES[currentSlide].description}
            </motion.p>

            <div className="flex gap-3">
              <Button
                variant="outline" 
                onClick={prevSlide}
                disabled={currentSlide === 0}
                className="w-10 h-10 p-0"
              >
                ←
              </Button>
              <Button
                variant="outline"
                onClick={nextSlide} 
                disabled={currentSlide === SLIDES.length - 1}
                className="w-10 h-10 p-0"
              >
                →
              </Button>
            </div>
          </motion.div>
        </div>
      </div>
    </section>
  );
}