"use client";
import { use } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useState, useRef } from "react";
import { motion } from "framer-motion";
import { api } from "@/lib/api";
import { useAuth } from "@/hooks/useAuth";
import WindowBar from "@/components/ui/WindowBar";
import Node from "@/components/ui/Node";
import StickyNote from "@/components/ui/StickyNote";
import Button from "@/components/ui/Button";
import SeatMap from "@/components/SeatMap";
import CheckoutRail from "@/components/CheckoutRail";
import { useWebSocket } from "@/hooks/useWebSocket";
import type { ShowSeatRead } from "@/lib/types";

interface Props {
  params: Promise<{ id: string }>;
}

export default function EventDetailPage(props: Props) {
  const params = use(props.params);
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [selectedSeats, setSelectedSeats] = useState<string[]>([]);
  const [activeRole, setActiveRole] = useState<"customer" | "organiser" | "admin">("customer");
  
  const { data: event, isLoading: eventLoading } = useQuery({
    queryKey: ["event", params.id],
    queryFn: () => api.getEvent(params.id),
  });

  const { data: seatmap, isLoading: seatmapLoading } = useQuery({
    queryKey: ["seatmap", params.id],
    queryFn: () => api.getSeatmap(params.id),
    enabled: !!params.id,
  });

  const createHoldMutation = useMutation({
    mutationFn: (seatIds: string[]) => api.createHold(params.id, seatIds),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["seatmap", params.id] });
      setSelectedSeats([]);
    },
    onError: (error) => {
      console.error("Hold failed:", error);
    },
  });

  // WebSocket connection for live updates
  useWebSocket(`/shows/${seatmap?.show_id}/live`, {
    onMessage: (message) => {
      if (message.type === "seat.hold" || message.type === "seat.release" || message.type === "seat.sold") {
        queryClient.invalidateQueries({ queryKey: ["seatmap", params.id] });
      }
    },
  });

  const handleSeatClick = (seat: ShowSeatRead) => {
    if (!user) return;
    
    if (seat.status !== "available") return;
    
    setSelectedSeats(prev => {
      if (prev.includes(seat.show_seat_id)) {
        return prev.filter(id => id !== seat.show_seat_id);
      } else {
        return [...prev, seat.show_seat_id];
      }
    });
  };

  const handleCreateHold = () => {
    if (selectedSeats.length === 0) return;
    createHoldMutation.mutate(selectedSeats);
  };

  if (eventLoading || seatmapLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-[var(--ink-soft)]">Loading event...</div>
      </div>
    );
  }

  if (!event || !seatmap) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="bg-[var(--note-violet)] p-4 rounded-[2px] border border-[var(--line)]">
          <p className="text-[var(--ink)] text-sm">Event not found</p>
        </div>
      </div>
    );
  }

  const roles = [
    { key: "customer", label: "Customer", actions: "BROWSE · BOOK" },
    { key: "organiser", label: "Organiser", actions: "PUBLISH · MANAGE" },
    { key: "admin", label: "Admin", actions: "AUDIT · CONTROL" },
  ] as const;

  return (
    <div className="min-h-screen flex bg-[var(--bg)]">
      {/* Main bench area */}
      <div className="flex-1 p-6">
        <motion.div
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
          className="bg-[var(--panel)] border border-[var(--line)] rounded-[2px] shadow-[var(--shadow-node)] overflow-hidden h-full"
        >
          {/* Window bar */}
          <WindowBar 
            breadcrumb={`BOOKING / ${event.title.toUpperCase()} / SEAT MAP`}
            live={true}
          />

          <div className="flex h-full">
            {/* Left sidebar - Roles */}
            <div className="w-64 border-r border-[var(--line)] bg-[var(--panel-2)]">
              <div className="p-4 border-b border-[var(--line)]">
                <div className="mono text-xs text-[var(--ink-soft)] mb-3">ROLES</div>
                <div className="space-y-1">
                  {roles.map((role) => (
                    <button
                      key={role.key}
                      onClick={() => setActiveRole(role.key)}
                      className={`w-full text-left p-3 rounded-[2px] transition-colors ${
                        activeRole === role.key 
                          ? "bg-[var(--panel-2)] border-l-4 border-l-[var(--ink)]" 
                          : "hover:bg-[var(--panel)]"
                      }`}
                    >
                      <div className="font-medium text-[var(--ink)] text-sm">
                        {role.label}
                      </div>
                      <div className="mono text-xs text-[var(--ink-soft)] mt-1">
                        {role.actions}
                      </div>
                    </button>
                  ))}
                </div>
              </div>
              
              {/* Live activity feed */}
              <div className="p-4">
                <div className="mono text-xs text-[var(--ink-soft)] mb-3">LIVE ACTIVITY</div>
                <div 
                  className="bg-[var(--bg)] border border-[var(--line)] rounded-[2px] p-3 text-xs space-y-2 transform rotate-1 shadow-[var(--shadow-node)]"
                  style={{ transform: "rotate(1deg)" }}
                >
                  <div className="text-[var(--ink-soft)]">
                    user_8241 held B12 · 04:32 left
                  </div>
                  <div className="text-[var(--ink-soft)]">
                    Editing: order #4821
                  </div>
                  <div className="text-[var(--accent)]">
                    ● 12 viewing now
                  </div>
                </div>
              </div>
            </div>

            {/* Canvas area */}
            <div className="flex-1 overflow-hidden relative">
              {/* Dotted grid background */}
              <div 
                className="absolute inset-0 opacity-20"
                style={{
                  backgroundImage: "radial-gradient(circle, var(--line) 1px, transparent 1px)",
                  backgroundSize: "24px 24px"
                }}
              />
              
              <div className="relative p-6 h-full overflow-auto">
                {/* Pipeline flowchart */}
                <div className="flex items-center justify-center gap-4 mb-8 pb-6 border-b border-[var(--line)]">
                  <Node filled>SELECT</Node>
                  <span className="text-[var(--ink-soft)]">→</span>
                  <Node filled={selectedSeats.length > 0}>HOLD 5:00</Node>
                  <span className="text-[var(--ink-soft)]">→</span>
                  <Node>◇ PAID IN TIME?</Node>
                  <span className="text-[var(--ink-soft)]">→</span>
                  <Node active>YES</Node>
                  <span className="text-[var(--ink-soft)]">→</span>
                  <Node active className="bg-[var(--accent)]">TICKETED</Node>
                  <div className="mx-2 text-[var(--ink-soft)]">/</div>
                  <Node>NO</Node>
                  <span className="text-[var(--ink-soft)]">→</span>
                  <Node>RELEASE</Node>
                  <span className="text-[var(--ink-soft)]">→</span>
                  <Node>WAITLIST OFFER</Node>
                </div>

                {/* Seat map */}
                <SeatMap 
                  seatmap={seatmap}
                  selectedSeats={selectedSeats}
                  onSeatClick={handleSeatClick}
                />

                {/* Sticky notes */}
                <div className="absolute top-20 right-6 space-y-4 max-w-xs">
                  <StickyNote color="violet" rotation={-2}>
                    Holds expire in 5:00. Every released seat is a seat somebody else can buy.
                  </StickyNote>
                  
                  <StickyNote color="blue" rotation={1.5}>
                    Sold out? Join the waitlist — offers cascade automatically.
                  </StickyNote>
                </div>

                {/* Bottom status chips */}
                <div className="absolute bottom-6 left-6 right-6 flex items-center justify-between">
                  <div className="flex gap-2">
                    <span className="mono text-xs bg-[var(--panel)] border border-[var(--line)] px-2 py-1 rounded-[2px]">
                      REDIS TTL
                    </span>
                    <span className="mono text-xs bg-[var(--panel)] border border-[var(--line)] px-2 py-1 rounded-[2px]">
                      SET NX
                    </span>
                    <span className="mono text-xs bg-[var(--panel)] border border-[var(--line)] px-2 py-1 rounded-[2px]">
                      FOR UPDATE
                    </span>
                    <span className="mono text-xs bg-[var(--panel)] border border-[var(--line)] px-2 py-1 rounded-[2px]">
                      WS LIVE
                    </span>
                  </div>
                  
                  <div className="mono text-xs text-[var(--ink-soft)]">
                    LIVE · NEVER OVERSOLD
                  </div>
                </div>
              </div>
            </div>
          </div>
        </motion.div>
      </div>

      {/* Checkout rail */}
      <CheckoutRail 
        event={event}
        seatmap={seatmap}
        selectedSeats={selectedSeats}
        onCreateHold={handleCreateHold}
        isCreatingHold={createHoldMutation.isPending}
      />
    </div>
  );
}