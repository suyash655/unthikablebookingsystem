"use client";
import React, { useState } from "react";
import { motion } from "framer-motion";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { useAuth } from "@/hooks/useAuth";
import Button from "./ui/Button";
import Node from "./ui/Node";
import { cn } from "@/lib/cn";
import type { Event, ShowSeatmapRead } from "@/lib/types";

interface Props {
  event: Event;
  seatmap: ShowSeatmapRead;
  selectedSeats: string[];
  onCreateHold: () => void;
  isCreatingHold: boolean;
}

export default function CheckoutRail({ 
  event, 
  seatmap, 
  selectedSeats, 
  onCreateHold, 
  isCreatingHold 
}: Props) {
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [showTicketStub, setShowTicketStub] = useState(false);

  // Calculate total for selected seats
  const selectedSeatDetails = seatmap.seats
    .filter(seat => selectedSeats.includes(seat.show_seat_id))
    .map(seat => {
      const category = seatmap.categories.find(c => c.id === seat.category_id);
      return {
        seat,
        category,
        price: category?.price || 0,
        label: `${seat.row_label}${seat.seat_number}`,
      };
    });

  const total = selectedSeatDetails.reduce((sum, item) => sum + item.price, 0);

  // Get current hold if any
  const activeHold = seatmap.my_active_hold;

  const createBookingMutation = useMutation({
    mutationFn: () => {
      if (!activeHold) throw new Error("No active hold");
      return api.createBooking(activeHold.hold_id);
    },
    onSuccess: () => {
      setShowTicketStub(true);
      queryClient.invalidateQueries({ queryKey: ["seatmap"] });
    },
  });

  const handlePayAndTicket = () => {
    createBookingMutation.mutate();
  };

  if (showTicketStub) {
    return <TicketStub event={event} />;
  }

  return (
    <motion.div
      initial={{ opacity: 0, x: 24 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1], delay: 0.2 }}
      className="w-80 p-6 bg-[var(--bg)] border-l border-[var(--line)] flex flex-col"
    >
      {/* Chat card style */}
      <div 
        className="bg-[var(--panel)] border border-[var(--line)] rounded-[2px] p-4 shadow-[var(--shadow-node)] transform rotate-1 mb-6"
        style={{ transform: "rotate(1deg)" }}
      >
        <div className="mono text-xs text-[var(--ink-soft)] mb-2">ORDER SUMMARY</div>
        
        <div className="space-y-3">
          <div>
            <h3 className="font-semibold text-[var(--ink)] mb-1">
              {event.title}
            </h3>
            <p className="text-sm text-[var(--ink-soft)] capitalize">
              {event.type} · {seatmap.venue.name}
            </p>
            <p className="text-sm text-[var(--ink-soft)]">
              {new Date(seatmap.date).toLocaleDateString()} at {seatmap.time}
            </p>
          </div>

          {selectedSeatDetails.length > 0 && (
            <div className="border-t border-[var(--line)] pt-3">
              <div className="mono text-xs text-[var(--ink-soft)] mb-2">SELECTED SEATS</div>
              {selectedSeatDetails.map(({ seat, category, price, label }) => (
                <div key={seat.show_seat_id} className="flex justify-between text-sm mb-1">
                  <span className="text-[var(--ink)]">{label}</span>
                  <span className="text-[var(--ink-soft)]">${price}</span>
                </div>
              ))}
            </div>
          )}

          {activeHold && (
            <div className="border-t border-[var(--line)] pt-3">
              <HoldCountdown expiresAt={activeHold.expires_at} />
            </div>
          )}

          {total > 0 && (
            <div className="border-t border-[var(--line)] pt-3 flex justify-between font-semibold">
              <span className="text-[var(--ink)]">Total</span>
              <span className="text-[var(--ink)]">${total.toFixed(2)}</span>
            </div>
          )}
        </div>
      </div>

      {/* Actions */}
      <div className="space-y-3 flex-1">
        {!user ? (
          <Button variant="primary" arrow className="w-full justify-center">
            Sign in to book
          </Button>
        ) : !activeHold && selectedSeats.length > 0 ? (
          <Button 
            variant="primary" 
            onClick={onCreateHold}
            disabled={isCreatingHold}
            className="w-full justify-center"
          >
            {isCreatingHold ? "Creating hold..." : `Hold ${selectedSeats.length} seats`}
          </Button>
        ) : activeHold ? (
          <Node 
            size="lg"
            active
            filled
            onClick={handlePayAndTicket}
            className="w-full h-12 text-base font-semibold bg-[var(--accent)] text-[var(--ink)]"
          >
            {createBookingMutation.isPending ? "Processing..." : "PAY & TICKET"}
          </Node>
        ) : (
          <div className="text-center text-[var(--ink-soft)] text-sm">
            Select seats to begin
          </div>
        )}

        {activeHold && (
          <Button 
            variant="outline" 
            onClick={() => api.releaseHold(activeHold.hold_id)}
            className="w-full justify-center"
          >
            Release hold
          </Button>
        )}
      </div>

      {/* Footer info */}
      <div className="text-xs text-[var(--ink-soft)] text-center mt-6">
        Secure booking · No double-sells
      </div>
    </motion.div>
  );
}

function HoldCountdown({ expiresAt }: { expiresAt: string }) {
  const [timeLeft, setTimeLeft] = useState("");

  React.useEffect(() => {
    const updateTimer = () => {
      const now = new Date().getTime();
      const expires = new Date(expiresAt).getTime();
      const diff = expires - now;

      if (diff <= 0) {
        setTimeLeft("EXPIRED");
        return;
      }

      const minutes = Math.floor(diff / 60000);
      const seconds = Math.floor((diff % 60000) / 1000);
      setTimeLeft(`${minutes}:${seconds.toString().padStart(2, '0')}`);
    };

    updateTimer();
    const interval = setInterval(updateTimer, 1000);
    return () => clearInterval(interval);
  }, [expiresAt]);

  const isUrgent = timeLeft !== "EXPIRED" && parseInt(timeLeft.split(':')[0]) === 0 && parseInt(timeLeft.split(':')[1]) < 60;

  return (
    <div className="text-center">
      <div className="mono text-xs text-[var(--ink-soft)] mb-1">HOLD EXPIRES</div>
      <motion.div 
        className={cn(
          "mono text-lg font-bold",
          isUrgent ? "text-[var(--accent)]" : "text-[var(--ink)]"
        )}
        animate={isUrgent ? { scale: [1, 1.05, 1] } : {}}
        transition={{ duration: 1, repeat: Infinity }}
      >
        {timeLeft}
      </motion.div>
    </div>
  );
}

function TicketStub({ event }: { event: Event }) {
  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.9 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
      className="w-80 p-6 bg-[var(--bg)] border-l border-[var(--line)] flex flex-col"
    >
      <div className="bg-[var(--accent)] border border-[var(--ink)] rounded-[2px] p-6 text-center relative overflow-hidden">
        {/* Confetti */}
        {Array.from({ length: 8 }).map((_, i) => (
          <motion.div
            key={i}
            className="absolute w-2 h-2 bg-[var(--accent-deep)]"
            initial={{ 
              x: Math.random() * 200 - 100, 
              y: -20, 
              rotate: 0, 
              opacity: 1 
            }}
            animate={{ 
              y: 300, 
              rotate: 360, 
              opacity: 0 
            }}
            transition={{ 
              duration: 2, 
              delay: i * 0.1,
              ease: "easeOut"
            }}
          />
        ))}

        <div className="mono text-xs text-[var(--ink)] mb-2">■ TICKETED</div>
        <h3 className="font-bold text-[var(--ink)] mb-2">{event.title}</h3>
        
        {/* QR code placeholder */}
        <div className="w-24 h-24 bg-[var(--ink)] mx-auto mb-4 rounded-[2px] flex items-center justify-center">
          <div className="text-[var(--accent)] text-xs font-mono">QR</div>
        </div>
        
        <div className="text-xs text-[var(--ink)] space-y-1">
          <div>Present at venue</div>
          <div className="mono">REF: #BK4821</div>
        </div>
        
        {/* Corner brackets */}
        <div className="absolute top-2 left-2">
          <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
            <path d="M1 1L1 8M1 1L8 1" stroke="var(--ink)" strokeWidth="2"/>
          </svg>
        </div>
        <div className="absolute top-2 right-2">
          <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
            <path d="M15 1L15 8M15 1L8 1" stroke="var(--ink)" strokeWidth="2"/>
          </svg>
        </div>
      </div>
    </motion.div>
  );
}