"use client";
import { motion } from "framer-motion";
import { forwardRef, type ButtonHTMLAttributes } from "react";
import { cn } from "@/lib/cn";

type Variant = "primary" | "outline" | "ghost";

interface Props extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant;
  arrow?: boolean;
}

const Button = forwardRef<HTMLButtonElement, Props>(
  ({ variant = "primary", arrow = false, children, className, ...props }, ref) => {
    return (
      <motion.button
        ref={ref}
        whileHover={{ scale: 1.05, boxShadow: "0 10px 30px rgba(232, 163, 59, 0.3)" }}
        whileTap={{ scale: 0.95 }}
        className={cn(
          "relative inline-flex items-center gap-2 px-6 py-3 text-sm font-semibold overflow-hidden",
          "border border-[#E8A33B] rounded-lg cursor-pointer select-none",
          "transition-all duration-300",
          variant === "primary" && "bg-[#E8A33B] text-white hover:bg-[#D4921F] shadow-lg hover:shadow-xl",
          variant === "outline" && "bg-transparent text-gray-900 hover:bg-gray-100",
          variant === "ghost" && "border-transparent text-gray-600 hover:text-gray-900 hover:bg-gray-50",
          className
        )}
        {...(props as React.ComponentProps<typeof motion.button>)}
      >
        {/* Shine effect */}
        <motion.span
          className="absolute inset-0 bg-gradient-to-r from-transparent via-white/20 to-transparent"
          initial={{ x: "-100%" }}
          whileHover={{ x: "100%" }}
          transition={{ duration: 0.6 }}
        />
        
        <span className="relative z-10 flex items-center gap-2">
          {children}
          {arrow && (
            <motion.span
              animate={{ x: [0, 4, 0], y: [0, -4, 0] }}
              transition={{ repeat: Infinity, duration: 1.5 }}
              className="inline-block"
              aria-hidden
            >
              ↗
            </motion.span>
          )}
        </span>
      </motion.button>
    );
  }
);

Button.displayName = "Button";
export default Button;
