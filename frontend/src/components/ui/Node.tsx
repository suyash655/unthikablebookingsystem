"use client";
import { motion } from "framer-motion";
import { cn } from "@/lib/cn";
import type { ReactNode } from "react";

interface Props {
  children: ReactNode;
  active?: boolean;
  filled?: boolean;
  onClick?: () => void;
  className?: string;
  size?: "sm" | "md" | "lg";
}

export default function Node({ 
  children, 
  active, 
  filled, 
  onClick, 
  className, 
  size = "md" 
}: Props) {
  const sizeClasses = {
    sm: "w-6 h-6 text-xs",
    md: "w-8 h-8 text-sm", 
    lg: "w-12 h-12 text-base"
  };

  return (
    <motion.button
      whileHover={onClick ? { scale: 1.05, y: -1 } : {}}
      whileTap={onClick ? { scale: 0.95 } : {}}
      onClick={onClick}
      disabled={!onClick}
      className={cn(
        "inline-flex items-center justify-center border rounded-[2px]",
        "font-medium text-center select-none transition-colors duration-200",
        sizeClasses[size],
        active && "border-[var(--ink)] bg-[var(--accent)] text-[var(--ink)]",
        !active && filled && "border-[var(--ink)] bg-[var(--panel)] text-[var(--ink)]",
        !active && !filled && "border-[var(--line)] bg-[var(--panel)] text-[var(--ink-soft)]",
        onClick && "cursor-pointer hover:border-[var(--ink)] hover:text-[var(--ink)]",
        !onClick && "cursor-default",
        className
      )}
    >
      {children}
    </motion.button>
  );
}