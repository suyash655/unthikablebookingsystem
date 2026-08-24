"use client";
import { motion, useInView } from "framer-motion";
import { useRef } from "react";

type Corner = "tl" | "tr" | "bl" | "br";

interface Props {
  corner?: Corner;
  size?: number;
  className?: string;
}

export default function CornerBracket({ corner = "tl", size = 24, className }: Props) {
  const ref = useRef<SVGSVGElement>(null);
  const inView = useInView(ref, { once: true, margin: "-50px" });

  // Build path for each corner
  const paths: Record<Corner, string> = {
    tl: `M ${size} 1 L 1 1 L 1 ${size}`,
    tr: `M 1 1 L ${size} 1 L ${size} ${size}`,
    bl: `M ${size} ${size} L 1 ${size} L 1 1`,
    br: `M 1 ${size} L ${size} ${size} L ${size} 1`,
  };

  const totalLen = size * 2;

  return (
    <svg
      ref={ref}
      width={size + 2}
      height={size + 2}
      viewBox={`0 0 ${size + 2} ${size + 2}`}
      fill="none"
      className={className}
      aria-hidden
    >
      <motion.path
        d={paths[corner]}
        stroke="var(--accent)"
        strokeWidth={2}
        strokeLinecap="square"
        strokeDasharray={totalLen}
        initial={{ strokeDashoffset: totalLen }}
        animate={inView ? { strokeDashoffset: 0 } : {}}
        transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
      />
    </svg>
  );
}
