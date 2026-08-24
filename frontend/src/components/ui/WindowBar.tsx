"use client";
import { cn } from "@/lib/cn";
import { motion } from "framer-motion";

interface WindowBarProps {
  breadcrumb?: string;
  live?: boolean;
  className?: string;
}

export default function WindowBar({ breadcrumb, live, className }: WindowBarProps) {
  return (
    <div
      className={cn(
        "flex items-center gap-3 px-3 h-9 border-b border-[var(--line)]",
        "bg-[var(--accent)] rounded-t-[2px]",
        className
      )}
    >
      {/* window squares */}
      <div className="flex gap-1.5">
        {[0, 1, 2].map((i) => (
          <motion.div
            key={i}
            className="w-3 h-3 border border-[var(--ink)] rounded-[1px] bg-[var(--accent-deep)]"
            animate={live ? { opacity: [1, 0.4, 1] } : {}}
            transition={{ duration: 2, repeat: Infinity, delay: i * 0.3 }}
          />
        ))}
      </div>

      {breadcrumb && (
        <span className="font-mono text-[11px] uppercase tracking-widest text-[var(--ink)] font-medium flex-1">
          {breadcrumb}
        </span>
      )}

      {live && (
        <span className="flex items-center gap-1.5 font-mono text-[11px] uppercase tracking-widest text-[var(--ink)] font-medium">
          <motion.span
            className="inline-block w-2 h-2 bg-[var(--ink)] rounded-[1px]"
            animate={{ opacity: [1, 0.3, 1] }}
            transition={{ duration: 1.5, repeat: Infinity }}
          />
          LIVE
        </span>
      )}
    </div>
  );
}
