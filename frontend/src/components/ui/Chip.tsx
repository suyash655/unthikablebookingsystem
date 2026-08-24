import { cn } from "@/lib/cn";

interface ChipProps {
  label: string;
  active?: boolean;
  onClick?: () => void;
  className?: string;
}

export default function Chip({ label, active, onClick, className }: ChipProps) {
  return (
    <button
      onClick={onClick}
      className={cn(
        "inline-flex items-center px-3 py-1 border border-[var(--line)] rounded-[2px]",
        "font-mono text-[11px] uppercase tracking-widest select-none cursor-pointer",
        "transition-colors duration-200",
        active
          ? "bg-[var(--ink)] text-[var(--bg)] border-[var(--ink)]"
          : "bg-[var(--panel)] text-[var(--ink-soft)] hover:bg-[var(--panel-2)] hover:text-[var(--ink)]",
        className
      )}
    >
      {label}
    </button>
  );
}
