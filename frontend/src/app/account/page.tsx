"use client";
import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import { useQuery } from "@tanstack/react-query";
import { useAuth } from "@/hooks/useAuth";
import { api } from "@/lib/api";
import WindowBar from "@/components/ui/WindowBar";
import HairlineRow from "@/components/ui/HairlineRow";
import StickyNote from "@/components/ui/StickyNote";
import { useRouter } from "next/navigation";

export default function AccountPage() {
  const { user } = useAuth();
  const router = useRouter();
  const [activeRole, setActiveRole] = useState<"customer" | "organiser" | "admin">("customer");
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  useEffect(() => {
    if (mounted && !user) {
      router.push("/sign-in");
    }
    if (mounted && user) {
      setActiveRole(
        user.role === "admin" ? "admin" : user.role === "organiser" ? "organiser" : "customer"
      );
    }
  }, [mounted, user, router]);

  // Don't render on server or before mount
  if (!mounted || !user) {
    return (
      <div className="min-h-screen flex items-center justify-center" style={{ background: "#F5F5F5" }}>
        <div style={{ color: "#666" }}>Loading...</div>
      </div>
    );
  }

  const roles = [
    { 
      key: "customer" as const, 
      label: "Customer", 
      actions: "MY TICKETS",
      available: true,
    },
    { 
      key: "organiser" as const, 
      label: "Organiser", 
      actions: "SALES · WAITLIST",
      available: user.role === "organiser" || user.role === "admin",
    },
    { 
      key: "admin" as const, 
      label: "Admin", 
      actions: "AUDIT · CONTROL",
      available: user.role === "admin",
    },
  ];

  return (
    <div className="min-h-screen flex bg-[var(--bg)]">
      {/* Sidebar */}
      <div className="w-64 border-r border-[var(--line)] bg-[var(--panel)] p-6">
        <motion.div
          initial={{ opacity: 0, x: -24 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
        >
          <div className="mb-6">
            <h2 className="font-semibold text-[var(--ink)] mb-1">{user.name}</h2>
            <p className="text-sm text-[var(--ink-soft)] capitalize">{user.role}</p>
          </div>

          <div className="mono text-xs text-[var(--ink-soft)] mb-3">ROLES</div>
          <div className="space-y-1">
            {roles.filter(role => role.available).map((role) => (
              <button
                key={role.key}
                onClick={() => setActiveRole(role.key)}
                className={`w-full text-left p-3 rounded-[2px] transition-colors ${
                  activeRole === role.key 
                    ? "bg-[var(--panel-2)] border-l-4 border-l-[var(--ink)]" 
                    : "hover:bg-[var(--panel-2)]"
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
        </motion.div>
      </div>

      {/* Main content */}
      <div className="flex-1 p-6">
        <motion.div
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1], delay: 0.1 }}
          className="bg-[var(--panel)] border border-[var(--line)] rounded-[2px] shadow-[var(--shadow-node)] overflow-hidden h-full"
        >
          <WindowBar breadcrumb={`ACCOUNT / ${activeRole.toUpperCase()}`} />
          
          <div className="p-6">
            {activeRole === "customer" && <CustomerView />}
            {activeRole === "organiser" && <OrganiserView />}
            {activeRole === "admin" && <AdminView />}
          </div>
        </motion.div>
      </div>
    </div>
  );
}

function CustomerView() {
  const { data: bookings = [], isLoading } = useQuery({
    queryKey: ["bookings"],
    queryFn: () => api.getBookings(),
  });

  const { data: waitlist } = useQuery({
    queryKey: ["waitlist"],
    queryFn: () => api.getWaitlist(),
  });

  return (
    <div className="space-y-6">
      <div>
        <h3 className="text-xl font-semibold text-[var(--ink)] mb-4">My Tickets</h3>
        
        {isLoading ? (
          <div className="text-[var(--ink-soft)]">Loading bookings...</div>
        ) : bookings.length > 0 ? (
          <div className="border border-[var(--line)] rounded-[2px] overflow-hidden">
            {bookings.map((booking, i) => (
              <HairlineRow key={booking.booking_id} index={i}>
                <div className="flex-1">
                  <h4 className="font-medium text-[var(--ink)]">{booking.event_title}</h4>
                  <p className="text-sm text-[var(--ink-soft)]">
                    {new Date(booking.date).toLocaleDateString()} at {booking.time}
                  </p>
                  <p className="text-sm text-[var(--ink-soft)]">
                    {booking.seats.length} seats · ${booking.total_amount}
                  </p>
                </div>
                
                <div className="text-right">
                  <div className={`text-sm font-medium ${
                    booking.status === "confirmed" 
                      ? "text-[var(--accent)]" 
                      : "text-[var(--ink-soft)]"
                  }`}>
                    {booking.status.toUpperCase()}
                  </div>
                  <div className="mono text-xs text-[var(--ink-soft)]">
                    #{booking.booking_reference.slice(0, 8)}
                  </div>
                </div>
              </HairlineRow>
            ))}
          </div>
        ) : (
          <StickyNote color="blue">
            No tickets yet — browse events to book your first show.
          </StickyNote>
        )}
      </div>

      {waitlist && waitlist.entries.length > 0 && (
        <div>
          <h3 className="text-xl font-semibold text-[var(--ink)] mb-4">Waitlist Status</h3>
          <div className="space-y-3">
            {waitlist.entries.map((entry) => (
              <div 
                key={entry.id}
                className="bg-[var(--panel-2)] border border-[var(--line)] rounded-[2px] p-3"
              >
                <div className="flex justify-between items-center">
                  <div>
                    <div className="font-medium text-[var(--ink)]">Position #{entry.position}</div>
                    <div className="text-sm text-[var(--ink-soft)]">{entry.status}</div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function OrganiserView() {
  return (
    <div className="space-y-6">
      <div>
        <h3 className="text-xl font-semibold text-[var(--ink)] mb-4">Sales Dashboard</h3>
        
        <div className="grid grid-cols-3 gap-4 mb-6">
          <div className="bg-[var(--panel-2)] border border-[var(--line)] rounded-[2px] p-4">
            <div className="mono text-xs text-[var(--accent)] mb-2">EVENTS CREATED</div>
            <div className="text-2xl font-bold text-[var(--ink)]">5</div>
          </div>
          
          <div className="bg-[var(--panel-2)] border border-[var(--line)] rounded-[2px] p-4">
            <div className="mono text-xs text-[var(--accent)] mb-2">TICKETS SOLD</div>
            <div className="text-2xl font-bold text-[var(--ink)]">247</div>
          </div>
          
          <div className="bg-[var(--panel-2)] border border-[var(--line)] rounded-[2px] p-4">
            <div className="mono text-xs text-[var(--accent)] mb-2">REVENUE</div>
            <div className="text-2xl font-bold text-[var(--ink)]">$12,450</div>
          </div>
        </div>
        
        <StickyNote color="violet">
          Event creation and management features coming soon — contact admin for new events.
        </StickyNote>
      </div>
    </div>
  );
}

function AdminView() {
  return (
    <div className="space-y-6">
      <div>
        <h3 className="text-xl font-semibold text-[var(--ink)] mb-4">System Audit</h3>
        
        <div className="bg-[var(--term-bg)] border border-[var(--line)] rounded-[2px] p-4 font-mono text-sm text-[var(--term-ink)]">
          <div className="space-y-1">
            <div>› system status: <span className="text-[var(--term-accent)]">operational</span></div>
            <div>› active holds: <span className="text-[var(--term-accent)]">12</span></div>
            <div>› redis keys: <span className="text-[var(--term-accent)]">347</span></div>
            <div>› db connections: <span className="text-[var(--term-accent)]">8/20</span></div>
            <div>› scheduler jobs: <span className="text-[var(--term-accent)]">2 active</span></div>
          </div>
        </div>
      </div>

      <div>
        <h3 className="text-xl font-semibold text-[var(--ink)] mb-4">RBAC Controls</h3>
        
        <div className="space-y-3">
          <div className="flex items-center justify-between p-3 bg-[var(--panel-2)] border border-[var(--line)] rounded-[2px]">
            <span className="text-[var(--ink)]">Customer Registration</span>
            <button className="mono text-xs bg-[var(--accent)] text-[var(--ink)] px-2 py-1 rounded-[2px]">
              ENABLED
            </button>
          </div>
          
          <div className="flex items-center justify-between p-3 bg-[var(--panel-2)] border border-[var(--line)] rounded-[2px]">
            <span className="text-[var(--ink)]">Organiser Self-Service</span>
            <button className="mono text-xs bg-[var(--line)] text-[var(--ink-soft)] px-2 py-1 rounded-[2px]">
              DISABLED
            </button>
          </div>
          
          <div className="flex items-center justify-between p-3 bg-[var(--panel-2)] border border-[var(--line)] rounded-[2px]">
            <span className="text-[var(--ink)]">Waitlist Auto-Cascade</span>
            <button className="mono text-xs bg-[var(--accent)] text-[var(--ink)] px-2 py-1 rounded-[2px]">
              ENABLED
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}