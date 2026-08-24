"use client";
import { motion } from "framer-motion";
import { cn } from "@/lib/cn";
import type { ReactNode } from "react";

type NoteColor = "violet" | "blue";

interface Props {
  color?: NoteColor;
  rotation?: number;
  children: ReactNode;
  className?: string;
}

export default function StickyNote({ color = "violet", rotation = -2, children, className }: Props) {
  const bg = color === "violet" ? "bg-[var(--note-violet)]" : "bg-[var(--note-blue)]";

  return (
    <motion.div
      initial={{ opacity: 0, rotate: 0 }}
      whileInView={{ opacity: 1, rotate: rotation }}
      whileHover={{ rotate: 0, y: -2, boxShadow: "4px 4px 0 rgba(23,20,16,0.18)" }}
      viewport={{ once: true, margin: "-40px" }}
      transition={{ duration: 0.5, ease: [0.16, 1, 0.3, 1] }}
      className={cn(
        "p-4 border border-[var(--line)] rounded-[2px] shadow-[var(--shadow-node)]",
        "text-[var(--ink)] text-sm leading-relaxed",
        bg,
        className
      )}
    >
      {children}
    </motion.div>
  );
}
