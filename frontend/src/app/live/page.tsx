"use client";
import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { useWebSocket } from "@/hooks/useWebSocket";
import WindowBar from "@/components/ui/WindowBar";
import type { WsMessage } from "@/lib/types";

interface LogEntry {
  id: string;
  timestamp: Date;
  type: "system" | "booking" | "hold" | "waitlist" | "stats";
  message: string;
  color?: string;
}

export default function LivePage() {
  const [logs, setLogs] = useState<LogEntry[]>([
    {
      id: "initial",
      timestamp: new Date(),
      type: "system",
      message: "the booking engine — live events streaming",
    },
  ]);

  const { data: health } = useQuery({
    queryKey: ["health"],
    queryFn: () => api.health(),
    refetchInterval: 5000,
  });

  // WebSocket connection for global stats/events
  useWebSocket("/ws/live", {
    onMessage: (message: WsMessage) => {
      const newLog: LogEntry = {
        id: Date.now().toString(),
        timestamp: new Date(),
        type: getLogType(message),
        message: formatMessage(message),
        color: getLogColor(message),
      };
      
      setLogs(prev => [...prev.slice(-49), newLog]); // Keep last 50 logs
    },
    onOpen: () => {
      setLogs(prev => [...prev, {
        id: Date.now().toString(),
        timestamp: new Date(),
        type: "system",
        message: "› websocket connected — listening for live events",
      }]);
    },
  });

  return (
    <div className="min-h-screen px-6 py-16">
      <div className="max-w-6xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
          className="mb-8"
        >
          <h1 className="text-3xl lg:text-5xl font-bold mb-4">
            <span className="text-[var(--ink)]">Live engine,</span>
            <br />
            <span className="text-[var(--muted)]">never oversold.</span>
          </h1>
          
          <p className="text-[var(--ink-soft)] mb-6">
            Real-time view of the booking engine — hold conflicts, waitlist cascades, and seat map updates.
          </p>

          {/* System status */}
          {health && (
            <div className="flex gap-4 mb-8">
              <StatusIndicator label="Database" status={health.database} />
              <StatusIndicator label="Redis" status={health.redis} />
              <StatusIndicator label="Scheduler" status={health.scheduler} />
              <StatusIndicator label="WebSocket" status="ok" />
            </div>
          )}
        </motion.div>

        {/* Terminal */}
        <motion.div
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1], delay: 0.1 }}
          className="bg-[var(--panel)] border border-[var(--line)] rounded-[2px] shadow-[var(--shadow-node)] overflow-hidden"
        >
          <WindowBar breadcrumb="LIVE / ENGINE / EVENTS" live />
          
          <div className="bg-[var(--term-bg)] text-[var(--term-ink)] p-6 font-mono text-sm h-96 overflow-auto">
            <div className="space-y-1">
              {logs.map((log) => (
                <LogLine key={log.id} log={log} />
              ))}
              
              {/* Blinking cursor */}
              <div className="flex items-center">
                <span className="text-[var(--term-accent)] mr-2">›</span>
                <motion.span
                  className="inline-block w-2 h-4 bg-[var(--term-accent)]"
                  animate={{ opacity: [1, 0, 1] }}
                  transition={{ duration: 1, repeat: Infinity }}
                />
              </div>
            </div>
          </div>
        </motion.div>

        {/* Global stats */}
        <motion.div
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1], delay: 0.2 }}
          className="mt-8 grid grid-cols-1 md:grid-cols-3 gap-6"
        >
          <StatsCard title="Active Holds" value="12" description="Seats currently held" />
          <StatsCard title="Live Viewers" value="47" description="Watching seat maps now" />
          <StatsCard title="Waitlist Queue" value="23" description="Awaiting seat offers" />
        </motion.div>
      </div>
    </div>
  );
}

function StatusIndicator({ label, status }: { label: string; status: string }) {
  const isOk = status === "ok";
  
  return (
    <div className="flex items-center gap-2">
      <motion.div
        className={`w-2 h-2 rounded-full ${
          isOk ? "bg-[var(--accent)]" : "bg-red-500"
        }`}
        animate={isOk ? { opacity: [1, 0.3, 1] } : {}}
        transition={{ duration: 2, repeat: Infinity }}
      />
      <span className="mono text-xs text-[var(--ink-soft)]">
        {label}: {status}
      </span>
    </div>
  );
}

function LogLine({ log }: { log: LogEntry }) {
  const timeStr = log.timestamp.toLocaleTimeString([], { 
    hour12: false, 
    hour: "2-digit", 
    minute: "2-digit", 
    second: "2-digit" 
  });

  return (
    <motion.div
      initial={{ opacity: 0, x: -10 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.3 }}
      className="flex items-start gap-2"
    >
      <span className="text-[var(--muted)] text-xs min-w-[4rem]">
        {timeStr}
      </span>
      
      {log.type !== "system" && (
        <span className="text-[var(--term-accent)] min-w-[1rem]">›</span>
      )}
      
      <span className={log.color || "text-[var(--term-ink)]"}>
        {log.message}
      </span>
    </motion.div>
  );
}

function StatsCard({ title, value, description }: { 
  title: string; 
  value: string; 
  description: string; 
}) {
  return (
    <div className="bg-[var(--panel)] border border-[var(--line)] rounded-[2px] p-4">
      <div className="mono text-xs text-[var(--accent)] mb-2">{title.toUpperCase()}</div>
      <div className="text-2xl font-bold text-[var(--ink)] mb-1">{value}</div>
      <div className="text-sm text-[var(--ink-soft)]">{description}</div>
    </div>
  );
}

// Helper functions
function getLogType(message: WsMessage): LogEntry["type"] {
  switch (message.type) {
    case "seat.hold":
    case "seat.release":
      return "hold";
    case "seat.sold":
      return "booking";
    case "waitlist.offer":
      return "waitlist";
    case "stats":
      return "stats";
    default:
      return "system";
  }
}

function formatMessage(message: WsMessage): string {
  switch (message.type) {
    case "seat.hold":
      return `hold ${message.seat_id} by ${message.user_alias} — expires in ${message.ttl_s}s`;
    case "seat.release":
      return `release ${message.seat_id} by ${message.user_alias}`;
    case "seat.sold":
      return `sold ${message.seat_id} to ${message.user_alias}`;
    case "waitlist.offer":
      return `waitlist offer ${message.seat_id} to ${message.user_alias} — expires ${message.expires_at}`;
    case "stats":
      return `stats update — ${message.viewing_now} viewers online`;
    case "presence.move":
      return `cursor ${message.user_alias} moved to (${message.x}, ${message.y})`;
    default:
      return JSON.stringify(message);
  }
}

function getLogColor(message: WsMessage): string {
  switch (message.type) {
    case "seat.hold":
      return "text-yellow-400";
    case "seat.release":
      return "text-blue-400";
    case "seat.sold":
      return "text-[var(--term-accent)]";
    case "waitlist.offer":
      return "text-purple-400";
    case "stats":
      return "text-green-400";
    default:
      return "text-[var(--term-ink)]";
  }
}