"use client";
import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { api } from "@/lib/api";
import type { EventType } from "@/lib/types";
import Link from "next/link";
import Image from "next/image";
import { PopcornLoader } from "@/components/ui/Loader";

const FILTERS = [
  { key: "all" as const, label: "ALL EVENTS" },
  { key: "movie" as const, label: "MOVIES" },
  { key: "concert" as const, label: "CONCERTS" },
];

export default function EventsPage() {
  const [filter, setFilter] = useState<"all" | EventType>("all");

  const { data: events = [], isLoading, error } = useQuery({
    queryKey: ["events", filter],
    queryFn: () => api.getEvents(filter === "all" ? undefined : filter),
  });

  return (
    <div className="min-h-screen" style={{ background: "#F5F5F5" }}>
      <div className="max-w-7xl mx-auto px-6 py-12">

        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
          className="text-center mb-12"
        >
          <h1 className="text-5xl lg:text-6xl font-bold mb-4" style={{ color: "#111111" }}>
            Discover Events
          </h1>
          <p className="text-xl mb-8 font-medium" style={{ color: "#444444" }}>
            Book movies and concerts with zero-oversell guarantee
          </p>

          {/* Filters */}
          <div className="flex flex-wrap justify-center gap-3">
            {FILTERS.map((f) => (
              <button
                key={f.key}
                onClick={() => setFilter(f.key)}
                style={
                  filter === f.key
                    ? { background: "#E8A33B", color: "#ffffff", border: "2px solid #E8A33B" }
                    : { background: "#ffffff", color: "#333333", border: "2px solid #dddddd" }
                }
                className="px-6 py-2.5 rounded-full font-semibold text-sm transition-all duration-200 hover:scale-105"
              >
                {f.label}
              </button>
            ))}
          </div>
        </motion.div>

        {/* Loading */}
        {isLoading && (
          <div className="flex flex-col items-center justify-center py-20">
            <PopcornLoader />
            <p className="mt-6 font-medium" style={{ color: "#666666" }}>
              Loading amazing events...
            </p>
          </div>
        )}

        {/* Error */}
        {error && (
          <div className="text-center py-20">
            <div
              className="inline-block p-6 rounded-xl border"
              style={{ background: "#fff0f0", borderColor: "#ffcccc" }}
            >
              <p className="font-medium mb-2" style={{ color: "#cc0000" }}>
                Failed to load events — is the backend running?
              </p>
              <button
                onClick={() => window.location.reload()}
                className="underline text-sm"
                style={{ color: "#aa0000" }}
              >
                Retry
              </button>
            </div>
          </div>
        )}

        {/* Events Grid */}
        {!isLoading && !error && events.length > 0 && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.5, delay: 0.1 }}
            className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6"
          >
            {events.map((event, i) => (
              <motion.div
                key={event.id}
                initial={{ opacity: 0, y: 30 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.4, delay: i * 0.06 }}
              >
                <Link href={`/events/${event.id}`}>
                  <div className="group cursor-pointer rounded-2xl overflow-hidden shadow-md hover:shadow-xl transition-shadow duration-300"
                    style={{ background: "#ffffff" }}
                  >
                    {/* Poster */}
                    <div className="relative aspect-[2/3] overflow-hidden bg-gray-200">
                      {event.poster_url ? (
                        <Image
                          src={event.poster_url}
                          alt={event.title}
                          fill
                          className="object-cover transition-transform duration-500 group-hover:scale-105"
                          sizes="(max-width: 640px) 100vw, (max-width: 1024px) 50vw, 25vw"
                        />
                      ) : (
                        <div className="w-full h-full flex items-center justify-center"
                          style={{ background: "linear-gradient(135deg, #e0e0e0, #c0c0c0)" }}
                        >
                          <span className="text-6xl">
                            {event.type === "movie" ? "🎬" : "🎵"}
                          </span>
                        </div>
                      )}

                      {/* Type badge */}
                      <div className="absolute top-3 left-3">
                        <span
                          className="px-3 py-1 rounded-full text-xs font-bold uppercase"
                          style={
                            event.type === "movie"
                              ? { background: "rgba(59,130,246,0.9)", color: "#ffffff" }
                              : { background: "rgba(139,92,246,0.9)", color: "#ffffff" }
                          }
                        >
                          {event.type}
                        </span>
                      </div>

                      {/* Hover overlay */}
                      <div className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-400 flex flex-col justify-end p-4"
                        style={{ background: "linear-gradient(to top, rgba(0,0,0,0.85) 0%, rgba(0,0,0,0.3) 60%, transparent 100%)" }}
                      >
                        <p className="text-white text-sm line-clamp-3 mb-2">
                          {event.description}
                        </p>
                        <span
                          className="text-xs font-bold flex items-center gap-1"
                          style={{ color: "#E8A33B" }}
                        >
                          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7l5 5m0 0l-5 5m5-5H6" />
                          </svg>
                          Book Now
                        </span>
                      </div>
                    </div>

                    {/* Info */}
                    <div className="p-4">
                      <h3
                        className="font-bold text-base line-clamp-1 mb-1 transition-colors duration-200 group-hover:text-[#E8A33B]"
                        style={{ color: "#111111" }}
                      >
                        {event.title}
                      </h3>
                      <p className="text-xs flex items-center gap-2" style={{ color: "#888888" }}>
                        <span className="relative flex h-2 w-2">
                          <span className="animate-ping absolute inline-flex h-full w-full rounded-full opacity-75"
                            style={{ background: "#E8A33B" }}
                          />
                          <span className="relative inline-flex rounded-full h-2 w-2"
                            style={{ background: "#E8A33B" }}
                          />
                        </span>
                        {new Date(event.created_at).toLocaleDateString("en-US", {
                          month: "short",
                          day: "numeric",
                          year: "numeric",
                        })}
                      </p>
                    </div>
                  </div>
                </Link>
              </motion.div>
            ))}
          </motion.div>
        )}

        {/* Empty state */}
        {!isLoading && !error && events.length === 0 && (
          <div className="text-center py-20">
            <div
              className="inline-block p-8 rounded-xl border"
              style={{ background: "#eef4ff", borderColor: "#c0d4ff" }}
            >
              <p className="text-lg" style={{ color: "#333333" }}>
                No {filter !== "all" ? filter + "s" : "events"} available yet
              </p>
              <p className="text-sm mt-2" style={{ color: "#666666" }}>
                Check back soon for new shows!
              </p>
            </div>
          </div>
        )}

      </div>
    </div>
  );
}
