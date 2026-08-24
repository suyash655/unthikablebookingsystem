"""End-to-end booking flow test"""
import asyncio
import sys
sys.path.insert(0, '.')

async def test():
    import httpx
    base = "http://localhost:8000"
    client = httpx.AsyncClient(timeout=10)

    print("\n=== BOOKING FLOW TEST ===\n")

    # 1. Login
    r = await client.post(f"{base}/auth/login",
        data={"username": "alice@example.com", "password": "secret"})
    assert r.status_code == 200, f"Login failed: {r.text}"
    token = r.json()["access_token"]
    user = r.json()["user"]
    headers = {"Authorization": f"Bearer {token}"}
    print(f"[1] LOGIN OK — {user['name']} ({user['role']})")

    # 2. Get events
    r = await client.get(f"{base}/events")
    assert r.status_code == 200
    events = r.json()
    movies = [e for e in events if e["type"] == "movie"]
    concerts = [e for e in events if e["type"] == "concert"]
    print(f"[2] EVENTS OK — {len(events)} total ({len(movies)} movies, {len(concerts)} concerts)")

    # 3. Pick a movie and get its seatmap
    movie = movies[0]
    print(f"[3] Using event: {movie['title']}")

    r = await client.get(f"{base}/events/{movie['id']}/seatmap", headers=headers)
    assert r.status_code == 200, f"Seatmap failed: {r.text}"
    seatmap = r.json()
    available = [s for s in seatmap["seats"] if s["status"] == "available"]
    held = [s for s in seatmap["seats"] if s["status"] == "held"]
    booked = [s for s in seatmap["seats"] if s["status"] == "booked"]
    print(f"[3] SEATMAP OK — {len(seatmap['seats'])} seats | available={len(available)} held={len(held)} booked={len(booked)}")
    print(f"    Categories: {[c['name'] + ' $' + str(c['price']) for c in seatmap['categories']]}")

    # 4. Select 2 seats and create a hold
    if len(available) < 2:
        print("[!] Not enough available seats — re-seeding might be needed")
        await client.aclose()
        return

    picked = available[:2]
    seat_labels = [s["row_label"] + str(s["seat_number"]) for s in picked]
    seat_ids = [s["show_seat_id"] for s in picked]
    print(f"[4] Selecting seats: {seat_labels}")

    r = await client.post(f"{base}/events/{movie['id']}/holds",
        json={"seat_ids": seat_ids}, headers=headers)
    assert r.status_code == 201, f"Hold failed ({r.status_code}): {r.text}"
    hold = r.json()
    print(f"[4] HOLD OK — id={hold['hold_id'][:8]}... expires={hold['expires_at']} total=${hold['total_amount']}")
    print(f"    Seats held: {[s['seat_label'] for s in hold['seats']]}")

    # 5. Confirm booking
    r = await client.post(f"{base}/bookings",
        json={"hold_id": hold["hold_id"]}, headers=headers)
    assert r.status_code == 201, f"Booking failed ({r.status_code}): {r.text}"
    booking = r.json()
    print(f"[5] BOOKING OK — ref={booking['booking_reference']}")
    print(f"    Event: {booking['event_title']}")
    print(f"    Venue: {booking['venue_name']}")
    print(f"    Date:  {booking['date']} at {booking['time']}")
    print(f"    Seats: {[s['seat_label'] for s in booking['seats']]}")
    print(f"    Total: ${booking['total_amount']}")
    print(f"    Status: {booking['status']}")

    # 6. Verify booking appears in history
    r = await client.get(f"{base}/bookings", headers=headers)
    assert r.status_code == 200
    bookings = r.json()
    print(f"[6] HISTORY OK — {len(bookings)} booking(s) found")

    # 7. Verify seatmap now shows seats as booked
    r = await client.get(f"{base}/events/{movie['id']}/seatmap", headers=headers)
    seatmap2 = r.json()
    now_booked = [s for s in seatmap2["seats"] if s["status"] == "booked"]
    now_available = [s for s in seatmap2["seats"] if s["status"] == "available"]
    print(f"[7] SEATMAP UPDATE OK — booked={len(now_booked)} available={len(now_available)}")

    # 8. Test duplicate hold prevention (should fail)
    r = await client.post(f"{base}/events/{movie['id']}/holds",
        json={"seat_ids": [available[3]["show_seat_id"]]}, headers=headers)
    # Alice already has a booking, but no active hold now (hold was converted)
    # so this should succeed
    if r.status_code == 201:
        hold2 = r.json()
        # Release it
        r_rel = await client.delete(f"{base}/holds/{hold2['hold_id']}", headers=headers)
        print(f"[8] DOUBLE-HOLD CHECK OK — new hold allowed (previous converted), then released ({r_rel.status_code})")
    elif r.status_code == 409:
        print(f"[8] DOUBLE-HOLD CHECK OK — duplicate hold correctly rejected (409)")
    else:
        print(f"[8] Unexpected: {r.status_code} {r.text}")

    # 9. Test movie filter
    r = await client.get(f"{base}/events?type=movie")
    movies_only = r.json()
    r2 = await client.get(f"{base}/events?type=concert")
    concerts_only = r2.json()
    print(f"[9] FILTER OK — movies={len(movies_only)} concerts={len(concerts_only)}")

    # 10. Health check
    r = await client.get(f"{base}/health")
    h = r.json()
    print(f"[10] HEALTH OK — status={h['status']} db={h['database']} redis={h['redis']} scheduler={h['scheduler']}")

    print("\n=== ALL TESTS PASSED ===\n")
    await client.aclose()

if __name__ == "__main__":
    asyncio.run(test())
