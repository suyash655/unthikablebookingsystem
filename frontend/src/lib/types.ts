// ── API types matching backend schemas ─────────────────────────────────────

export type UserRole = "customer" | "organiser" | "admin";
export type EventType = "movie" | "concert";
export type ShowStatus = "scheduled" | "completed" | "cancelled";
export type SeatStatus = "available" | "held" | "booked";
export type BookingStatus = "confirmed" | "cancelled";
export type WaitlistEntryStatus = "waiting" | "offered" | "expired" | "converted";
export type WaitlistOfferStatus = "pending" | "accepted" | "expired";

export interface User {
  id: string;
  email: string;
  name: string;
  role: UserRole;
  created_at: string;
}

export interface Token {
  access_token: string;
  refresh_token: string;
  token_type: string;
  user: User;
}

export interface Event {
  id: string;
  title: string;
  description: string | null;
  type: EventType;
  poster_url: string | null;
  organiser_id: string;
  created_at: string;
}

export interface Show {
  id: string;
  event_id: string;
  venue_id: string;
  date: string;
  time: string;
  status: ShowStatus;
  created_at: string;
}

export interface SeatMapCategory {
  id: string;
  name: string;
  color_hex: string;
  price: number;
}

export interface ShowSeatRead {
  show_seat_id: string;
  seat_id: string;
  row_label: string;
  seat_number: number;
  x_coord: number;
  y_coord: number;
  category_id: string;
  status: SeatStatus;
  version: number;
}

export interface ActiveHoldRead {
  hold_id: string;
  expires_at: string;
  show_seat_ids: string[];
}

export interface ShowSeatmapRead {
  show_id: string;
  event: { id: string; title: string; type: string };
  venue: { id: string; name: string; address: string };
  date: string;
  time: string;
  categories: SeatMapCategory[];
  seats: ShowSeatRead[];
  my_active_hold: ActiveHoldRead | null;
}

export interface HoldSeatDetail {
  show_seat_id: string;
  seat_label: string;
  category: string;
  price: number;
}

export interface HoldRead {
  hold_id: string;
  show_id: string;
  expires_at: string;
  ttl_seconds: number;
  seats: HoldSeatDetail[];
  total_amount: number;
}

export interface BookingSeatDetail {
  show_seat_id: string;
  seat_label: string;
  category: string;
  price_paid: number;
}

export interface BookingRead {
  booking_id: string;
  booking_reference: string;
  show_id: string;
  event_title: string;
  venue_name: string;
  date: string;
  time: string;
  status: BookingStatus;
  total_amount: number;
  seats: BookingSeatDetail[];
}

export interface WaitlistEntryRead {
  id: string;
  show_id: string;
  category_id: string;
  status: WaitlistEntryStatus;
  position: number;
  joined_at: string;
}

export interface WaitlistOfferRead {
  id: string;
  show_seat_id: string;
  seat_label: string;
  expires_at: string;
  status: WaitlistOfferStatus;
}

export interface WaitlistDashboard {
  entries: WaitlistEntryRead[];
  offers: WaitlistOfferRead[];
}

export interface HealthResponse {
  status: string;
  database: string;
  redis: string;
  scheduler: string;
}

// ── WebSocket message types ────────────────────────────────────────────────

export type WsMessage =
  | { type: "seat.hold"; seat_id: string; user_alias: string; ttl_s: number }
  | { type: "seat.release"; seat_id: string; user_alias: string }
  | { type: "seat.sold"; seat_id: string; user_alias: string }
  | { type: "presence.move"; user_alias: string; x: number; y: number }
  | { type: "waitlist.offer"; user_alias: string; seat_id: string; expires_at: string }
  | { type: "stats"; viewing_now: number };

// ── API error shape ────────────────────────────────────────────────────────

export interface ApiError {
  error: {
    code: string;
    message: string;
    details?: Record<string, unknown>;
  };
}
