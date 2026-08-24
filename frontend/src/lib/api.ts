// ── API client ──────────────────────────────────────────────────────────────

const BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

class ApiClient {
  private getToken(): string | null {
    if (typeof window === "undefined") return null;
    return localStorage.getItem("access_token");
  }

  private async request<T>(
    path: string,
    init: RequestInit = {}
  ): Promise<T> {
    const token = this.getToken();
    const headers: HeadersInit = {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...init.headers,
    };

    const res = await fetch(`${BASE}${path}`, { ...init, headers });

    if (!res.ok) {
      let body: unknown;
      try { body = await res.json(); } catch { body = {}; }
      throw { status: res.status, body };
    }

    if (res.status === 204) return undefined as T;
    return res.json() as Promise<T>;
  }

  // ── Auth ─────────────────────────────────────────────────────────────────
  login(email: string, password: string) {
    const form = new URLSearchParams({ username: email, password });
    return this.request<import("./types").Token>("/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: form.toString(),
    });
  }

  register(name: string, email: string, password: string) {
    return this.request<import("./types").User>("/auth/register", {
      method: "POST",
      body: JSON.stringify({ name, email, password }),
    });
  }

  refresh(refresh_token: string) {
    return this.request<import("./types").Token>("/auth/refresh", {
      method: "POST",
      body: JSON.stringify({ refresh_token }),
    });
  }

  // ── Events ────────────────────────────────────────────────────────────────
  getEvents(type?: "movie" | "concert") {
    const q = type ? `?type=${type}` : "";
    return this.request<import("./types").Event[]>(`/events${q}`);
  }

  getEvent(id: string) {
    return this.request<import("./types").Event>(`/events/${id}`);
  }

  // ── Shows / Seatmap ───────────────────────────────────────────────────────
  getShow(id: string) {
    return this.request<import("./types").Show>(`/shows/${id}`);
  }

  getSeatmap(eventId: string) {
    return this.request<import("./types").ShowSeatmapRead>(
      `/events/${eventId}/seatmap`
    );
  }

  // ── Holds ─────────────────────────────────────────────────────────────────
  createHold(eventId: string, seatIds: string[]) {
    return this.request<import("./types").HoldRead>(
      `/events/${eventId}/holds`,
      { method: "POST", body: JSON.stringify({ seat_ids: seatIds }) }
    );
  }

  releaseHold(holdId: string) {
    return this.request<void>(`/holds/${holdId}`, { method: "DELETE" });
  }

  // ── Bookings ──────────────────────────────────────────────────────────────
  createBooking(holdId: string) {
    return this.request<import("./types").BookingRead>("/bookings", {
      method: "POST",
      body: JSON.stringify({ hold_id: holdId }),
    });
  }

  getBookings() {
    return this.request<import("./types").BookingRead[]>("/bookings");
  }

  cancelBooking(bookingId: string) {
    return this.request<{ message: string }>(
      `/bookings/${bookingId}/cancel`,
      { method: "POST" }
    );
  }

  // ── Waitlist ──────────────────────────────────────────────────────────────
  getWaitlist() {
    return this.request<import("./types").WaitlistDashboard>("/waitlist");
  }

  joinWaitlist(showId: string, categoryId: string) {
    return this.request<import("./types").WaitlistEntryRead>("/waitlist", {
      method: "POST",
      body: JSON.stringify({ show_id: showId, category_id: categoryId }),
    });
  }

  acceptOffer(offerId: string) {
    return this.request<{ message: string }>(
      `/waitlist/offers/${offerId}/accept`,
      { method: "POST", body: JSON.stringify({}) }
    );
  }

  // ── Health ────────────────────────────────────────────────────────────────
  health() {
    return this.request<import("./types").HealthResponse>("/health");
  }

  // ── Admin ─────────────────────────────────────────────────────────────────
  createVenue(name: string, address: string) {
    return this.request<import("./types").Event>("/admin/venues", {
      method: "POST",
      body: JSON.stringify({ name, address }),
    });
  }
}

export const api = new ApiClient();
export const WS_BASE = (process.env.NEXT_PUBLIC_WS_URL ?? "ws://localhost:8000");
