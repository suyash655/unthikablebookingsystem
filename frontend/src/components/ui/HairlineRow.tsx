"use client";
import { motion } from "framer-motion";
import { cn } from "@/lib/cn";
import type { ReactNode } from "react";

interface Props {
  children: ReactNode;
  onClick?: () => void;
  className?: string;
  index?: number;
}

export default function HairlineRow({ children, onClick, className, index = 0 }: Props) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 24 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, margin: "-30px" }}
      transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1], delay: index * 0.07 }}
      onClick={onClick}
      className={cn(
        "flex items-center gap-4 px-4 py-3.5 border-b border-[var(--line)]",
        "transition-colors duration-200",
        onClick && "cursor-pointer hover:bg-[var(--panel)] group",
        className
      )}
    >
      {children}
    </motion.div>
  );
}
