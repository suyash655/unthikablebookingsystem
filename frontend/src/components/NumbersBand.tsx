"use client";
import { useRef, useState } from "react";
import { motion, useInView, useMotionValue, useTransform, animate } from "framer-motion";
import { useEffect } from "react";
import CornerBracket from "./ui/CornerBracket";
import Link from "next/link";

const STATS = [
  { label: "Events hosted", value: 500, suffix: "+", partial: false },
  { label: "Tickets issued", value: 1.2, suffix: "M", partial: true },
  { label: "Double-sold seats", value: 0, suffix: "", partial: false },
  { label: "Waitlist fill rate", value: 98, suffix: "%", partial: false },
];

export default function NumbersBand() {
  const ref = useRef(null);
  const inView = useInView(ref, { once: true, margin: "-100px" });

  return (
    <section 
      ref={ref} 
      className="relative px-6 py-16 border-t border-[var(--line)]"
      style={{ background: "var(--bg-lines)" }}
    >
      {/* Orange tab */}
      <div className="absolute top-0 left-6 bg-[var(--accent)] px-4 py-1 border-l border-r border-t border-[var(--line)] rounded-t-[2px]">
        <span className="mono text-[var(--ink)] text-xs">BY THE NUMBERS</span>
      </div>
      
      {/* Corner bracket */}
      <div className="absolute top-0 right-6">
        <CornerBracket corner="tr" />
      </div>

      <div className="max-w-7xl mx-auto pt-8">
        <motion.div
          initial={{ opacity: 0, y: 24 }}
          animate={inView ? { opacity: 1, y: 0 } : {}}
          transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
          className="mb-8"
        >
          <h2 className="text-3xl lg:text-5xl font-bold mb-4">
            <span className="text-[var(--ink)]">Zero oversells,</span>
            <br />
            <span className="text-[var(--muted)]">by the numbers.</span>
          </h2>
          
          <p className="text-[var(--ink-soft)] mb-4">
            Production-grade concurrency with Redis TTL + Postgres row locking.
          </p>
          
          <Link 
            href="/system-design" 
            className="underline underline-offset-4 text-[var(--ink)] hover:text-[var(--accent)] transition-colors"
          >
            Read the system design →
          </Link>
        </motion.div>

        {/* Stats bars */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {STATS.map((stat, i) => (
            <StatBar key={stat.label} stat={stat} index={i} inView={inView} />
          ))}
        </div>
      </div>
    </section>
  );
}

function StatBar({ 
  stat, 
  index, 
  inView 
}: { 
  stat: typeof STATS[0]; 
  index: number; 
  inView: boolean; 
}) {
  const [displayValue, setDisplayValue] = useState(0);
  const progress = useMotionValue(0);
  const height = useTransform(progress, [0, 1], ["0%", "100%"]);

  useEffect(() => {
    if (inView) {
      let start = 0;
      const end = stat.value;
      const duration = 1500;
      const startTime = Date.now() + (index * 200);
      
      const updateValue = () => {
        const elapsed = Date.now() - startTime;
        const progress = Math.min(elapsed / duration, 1);
        
        if (progress >= 0) {
          const eased = 1 - Math.pow(1 - progress, 3); // ease out cubic
          const current = start + (end - start) * eased;
          setDisplayValue(current);
        }
        
        if (progress < 1) {
          requestAnimationFrame(updateValue);
        }
      };
      
      requestAnimationFrame(updateValue);
      
      // Animate the bar
      animate(progress, 1, {
        duration: 1.2,
        delay: index * 0.2,
        ease: [0.16, 1, 0.3, 1],
      });
    }
  }, [inView, stat.value, index]);

  const formattedValue = stat.value < 1 ? displayValue.toFixed(1) : Math.round(displayValue);

  return (
    <motion.div
      initial={{ opacity: 0, y: 24 }}
      animate={inView ? { opacity: 1, y: 0 } : {}}
      transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1], delay: index * 0.1 }}
      className="space-y-3"
    >
      <div className="flex items-end gap-1">
        <span className="text-2xl font-bold text-[var(--ink)]">
          {formattedValue}
        </span>
        <span className="text-lg text-[var(--ink-soft)]">{stat.suffix}</span>
      </div>
      
      <div className="h-24 border border-[var(--ink)] bg-transparent relative overflow-hidden">
        <motion.div 
          className={`absolute bottom-0 left-0 right-0 ${
            stat.partial ? "bg-[var(--hatch)]" : "bg-[var(--accent)]"
          }`}
          style={{ height }}
        />
        {stat.partial && (
          <div className="absolute top-0 left-0 right-0 bg-[var(--hatch-gray)] h-1/3" />
        )}
      </div>
      
      <p className="mono text-xs text-[var(--ink-soft)] uppercase">
        {stat.label}
      </p>
    </motion.div>
  );
}