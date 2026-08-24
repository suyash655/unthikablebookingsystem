"use client";
import { motion } from "framer-motion";

export default function VenueMarquee() {
  const venues = [
    // Simple line-art SVG representations of venues
    { id: "cinema1", icon: "🎬", label: "Starlight Cinema" },
    { id: "arena1", icon: "🎭", label: "Grand Arena" },
    { id: "theater1", icon: "🎪", label: "Metro Theater" },
    { id: "club1", icon: "🎵", label: "Jazz Club" },
    { id: "hall1", icon: "🏛️", label: "Symphony Hall" },
    { id: "venue1", icon: "🎤", label: "Live Venue" },
  ];

  return (
    <div className="relative overflow-hidden h-16 border border-gray-200 rounded-lg bg-white shadow-sm">
      <motion.div
        className="flex items-center gap-8 h-full"
        animate={{ x: [-400, 0] }}
        transition={{ 
          duration: 60, 
          repeat: Infinity, 
          ease: "linear",
          repeatType: "loop" 
        }}
        whileHover={{ animationPlayState: "paused" }}
      >
        {/* Duplicate content for seamless loop */}
        {[...venues, ...venues, ...venues].map((venue, i) => (
          <div 
            key={`${venue.id}-${i}`}
            className="flex items-center gap-2 whitespace-nowrap flex-shrink-0"
          >
            <span className="text-2xl">{venue.icon}</span>
            <span className="font-mono text-gray-700 font-medium text-sm">{venue.label}</span>
          </div>
        ))}
      </motion.div>
      
      {/* Fade edges */}
      <div className="absolute inset-y-0 left-0 w-8 bg-gradient-to-r from-white to-transparent pointer-events-none" />
      <div className="absolute inset-y-0 right-0 w-8 bg-gradient-to-l from-white to-transparent pointer-events-none" />
    </div>
  );
}