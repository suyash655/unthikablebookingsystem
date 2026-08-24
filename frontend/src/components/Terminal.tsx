"use client";
import { useState, useEffect, useRef } from "react";
import { motion, useInView } from "framer-motion";

const TERMINAL_LINES = [
  { type: "comment", text: "the booking engine — type `help`, or press a key below" },
  { type: "prompt", text: "open seatmap" },
  { type: "output", text: "restoring holds — TTLs, locks, what is open" },
  { type: "success", text: "SET NX seat:B12 OK — hold 300s" },
  { type: "output", text: "row lock acquired — order #4821" },
  { type: "prompt", text: "waitlist cascade — offer sent, expires in 24h" },
];

export default function Terminal() {
  const ref = useRef(null);
  const inView = useInView(ref, { once: true, margin: "-100px" });
  const [visibleLines, setVisibleLines] = useState<number>(0);
  const [currentText, setCurrentText] = useState("");
  const [currentLineIndex, setCurrentLineIndex] = useState(0);
  
  useEffect(() => {
    if (!inView) return;
    
    const timer = setTimeout(() => {
      if (currentLineIndex < TERMINAL_LINES.length) {
        const line = TERMINAL_LINES[currentLineIndex];
        const targetText = line.text;
        
        if (currentText.length < targetText.length) {
          setCurrentText(targetText.slice(0, currentText.length + 1));
        } else {
          setVisibleLines(currentLineIndex + 1);
          setCurrentLineIndex(currentLineIndex + 1);
          setCurrentText("");
        }
      }
    }, currentText.length < TERMINAL_LINES[currentLineIndex]?.text.length ? 12 : 800);
    
    return () => clearTimeout(timer);
  }, [inView, currentText, currentLineIndex]);
  
  return (
    <section ref={ref} className="px-6 py-16 bg-[var(--term-bg)] text-[var(--term-ink)]">
      <div className="max-w-4xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 24 }}
          animate={inView ? { opacity: 1, y: 0 } : {}}
          transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
          className="bg-[var(--term-bg)] border border-[var(--line)] rounded-[2px] p-6 font-mono text-sm overflow-hidden"
          style={{ minHeight: "200px" }}
        >
          {TERMINAL_LINES.slice(0, visibleLines).map((line, i) => (
            <div key={i} className="mb-2">
              <TerminalLine line={line} />
            </div>
          ))}
          
          {currentLineIndex < TERMINAL_LINES.length && (
            <div className="mb-2 flex items-center">
              {TERMINAL_LINES[currentLineIndex].type === "prompt" && (
                <span className="text-[var(--term-accent)] mr-2">›</span>
              )}
              <span>{currentText}</span>
              <motion.span 
                className="inline-block w-2 h-4 bg-[var(--term-ink)] ml-1"
                animate={{ opacity: [1, 0, 1] }}
                transition={{ duration: 1, repeat: Infinity }}
              />
            </div>
          )}
        </motion.div>
      </div>
    </section>
  );
}

function TerminalLine({ line }: { line: typeof TERMINAL_LINES[0] }) {
  const colors = {
    comment: "text-[var(--muted)]",
    prompt: "text-[var(--term-accent)]",
    output: "text-[var(--term-ink)]",
    success: "text-[var(--term-accent)]",
  };

  return (
    <div className="flex items-start">
      {line.type === "prompt" && (
        <span className="text-[var(--term-accent)] mr-2">›</span>
      )}
      <span className={colors[line.type as keyof typeof colors]}>
        {line.text}
      </span>
    </div>
  );
}