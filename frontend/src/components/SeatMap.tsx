"use client";
import { motion } from "framer-motion";
import { cn } from "@/lib/cn";
import type { ShowSeatmapRead, ShowSeatRead } from "@/lib/types";

interface Props {
  seatmap: ShowSeatmapRead;
  selectedSeats: string[];
  onSeatClick: (seat: ShowSeatRead) => void;
}

export default function SeatMap({ seatmap, selectedSeats, onSeatClick }: Props) {
  // Group seats by row for display
  const seatsByRow = seatmap.seats.reduce((acc, seat) => {
    if (!acc[seat.row_label]) {
      acc[seat.row_label] = [];
    }
    acc[seat.row_label].push(seat);
    return acc;
  }, {} as Record<string, ShowSeatRead[]>);

  // Sort rows and seats within rows
  const sortedRows = Object.keys(seatsByRow).sort();
  
  // Get category color map
  const categoryColors = seatmap.categories.reduce((acc, cat) => {
    acc[cat.id] = cat.color_hex;
    return acc;
  }, {} as Record<string, string>);

  return (
    <div className="flex flex-col items-center space-y-3 max-w-4xl mx-auto">
      {/* Stage/Screen indicator */}
      <div className="w-full max-w-2xl h-2 bg-[var(--accent)] rounded-[2px] mb-8 relative">
        <div className="absolute -bottom-6 left-1/2 transform -translate-x-1/2 mono text-xs text-[var(--ink-soft)]">
          STAGE
        </div>
      </div>

      {/* Seat grid */}
      {sortedRows.map((rowLabel, rowIndex) => {
        const seatsInRow = seatsByRow[rowLabel].sort((a, b) => a.seat_number - b.seat_number);
        
        return (
          <motion.div
            key={rowLabel}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: rowIndex * 0.05 }}
            className="flex items-center gap-2"
          >
            {/* Row label */}
            <div className="w-8 text-center mono text-sm text-[var(--ink-soft)] mr-2">
              {rowLabel}
            </div>

            {/* Seats */}
            <div className="flex gap-1">
              {seatsInRow.map((seat) => (
                <SeatButton
                  key={seat.show_seat_id}
                  seat={seat}
                  selected={selectedSeats.includes(seat.show_seat_id)}
                  color={categoryColors[seat.category_id]}
                  onClick={() => onSeatClick(seat)}
                />
              ))}
            </div>

            {/* Row label (right side) */}
            <div className="w-8 text-center mono text-sm text-[var(--ink-soft)] ml-2">
              {rowLabel}
            </div>
          </motion.div>
        );
      })}

      {/* Legend */}
      <div className="mt-8 pt-6 border-t border-[var(--line)] w-full">
        <div className="flex flex-wrap justify-center gap-4">
          {seatmap.categories.map((category) => (
            <div key={category.id} className="flex items-center gap-2">
              <div
                className="w-4 h-4 border border-[var(--ink)] rounded-[2px]"
                style={{ backgroundColor: category.color_hex }}
              />
              <span className="mono text-xs text-[var(--ink-soft)]">
                {category.name} · ${category.price}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

interface SeatButtonProps {
  seat: ShowSeatRead;
  selected: boolean;
  color: string;
  onClick: () => void;
}

function SeatButton({ seat, selected, color, onClick }: SeatButtonProps) {
  const getStatusClass = () => {
    switch (seat.status) {
      case "available":
        return selected 
          ? "bg-[var(--accent)] border-[var(--ink)]" 
          : "bg-[var(--panel)] border-[var(--line)] hover:border-[var(--ink)]";
      case "held":
        return "bg-[var(--hatch)] border-[var(--ink)]";
      case "booked":
        return "bg-[var(--hatch-gray)] border-[var(--ink)]";
      default:
        return "bg-[var(--panel)] border-[var(--line)]";
    }
  };

  const isClickable = seat.status === "available";

  return (
    <motion.button
      whileHover={isClickable ? { scale: 1.1, y: -1 } : {}}
      whileTap={isClickable ? { scale: 0.95 } : {}}
      onClick={isClickable ? onClick : undefined}
      disabled={!isClickable}
      className={cn(
        "w-6 h-6 border rounded-[2px] text-xs font-mono transition-colors",
        "flex items-center justify-center relative",
        getStatusClass(),
        !isClickable && "cursor-not-allowed opacity-60"
      )}
      aria-label={`Row ${seat.row_label} seat ${seat.seat_number}, ${seat.status}`}
      title={`${seat.row_label}${seat.seat_number} - ${seat.status}`}
    >
      <span className="text-[8px] font-bold text-[var(--ink)]">
        {seat.seat_number}
      </span>
    </motion.button>
  );
}