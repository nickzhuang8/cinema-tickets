import { useState } from 'react';
import { api } from '../api';
import { useNotify } from '../components/Notification';

export default function LookupBooking() {
    const [ref, setRef] = useState('');
    const [name, setName] = useState('');
    const [booking, setBooking] = useState(null);
    const [loading, setLoading] = useState(false);
    const notify = useNotify();

    async function lookup(e) {
        e.preventDefault();
        if (!ref.trim()) { notify('Enter booking reference', 'error'); return; }
        setLoading(true);
        try {
            const data = await api.getBookingByRef(ref.trim());
            setBooking(data);
        } catch (err) {
            notify(err.error || 'Not found', 'error');
            setBooking(null);
        }
        setLoading(false);
    }

    async function cancelBooking() {
        if (!window.confirm('Cancel this booking? This cannot be undone.')) return;
        if (!name.trim()) { notify('Enter your name to confirm cancellation', 'error'); return; }
        try {
            await api.cancelByRef({ bookingRef: ref.trim(), customerName: name.trim() });
            notify('Booking cancelled successfully');
            setBooking(null);
            setRef('');
            setName('');
        } catch (err) {
            notify(err.error || 'Cancellation failed', 'error');
        }
    }

    return (
        <>
            <h2 className="section-title">Find Your Booking</h2>
            <div className="booking-panel" style={{ marginTop: 0 }}>
                <h3>Lookup by Reference</h3>
                <p style={{ color: '#aaa', fontSize: 13, marginBottom: 14 }}>
                    Enter the booking reference you received when you booked (e.g. TKT-A4F2C9B1)
                </p>
                <form onSubmit={lookup}>
                    <div className="form-group">
                        <label>Booking Reference</label>
                        <input value={ref} onChange={e => setRef(e.target.value)} placeholder="TKT-XXXXXXXX" style={{ textTransform: 'uppercase' }} />
                    </div>
                    <button className="btn btn-primary" type="submit" disabled={loading}>
                        {loading ? 'Looking up...' : 'Find Booking'}
                    </button>
                </form>

                {booking && (
                    <div style={{ marginTop: 20, padding: 16, background: '#0f3460', borderRadius: 8 }}>
                        <p style={{ color: '#4ecca3', fontWeight: 'bold', marginBottom: 8 }}>Booking Found</p>
                        <p style={{ color: '#ccc', fontSize: 13 }}>Reference: <strong style={{ color: '#4ecca3', fontFamily: 'monospace' }}>{booking.booking_ref}</strong></p>
                        <p style={{ color: '#ccc', fontSize: 13 }}>Movie: <strong>{booking.movie_title}</strong></p>
                        <p style={{ color: '#ccc', fontSize: 13 }}>Seats: {booking.seat_codes}</p>
                        <p style={{ color: '#ccc', fontSize: 13 }}>Total: ${booking.total_price.toFixed(2)}</p>
                        <p style={{ color: '#ccc', fontSize: 13 }}>Status: <span style={{ color: booking.status === 'confirmed' ? '#4ecca3' : '#e94560' }}>{booking.status}</span></p>

                        {booking.status === 'confirmed' && (
                            <div style={{ marginTop: 14 }}>
                                <div className="form-group">
                                    <label>Your Name (to confirm cancellation)</label>
                                    <input value={name} onChange={e => setName(e.target.value)} placeholder="Enter the name used at booking" />
                                </div>
                                <button className="btn-cancel" style={{ width: '100%', padding: 10 }} onClick={cancelBooking}>Cancel This Booking</button>
                            </div>
                        )}
                    </div>
                )}
            </div>

            <div style={{ textAlign: 'center', marginTop: 20 }}>
                <p style={{ color: '#aaa', fontSize: 13 }}>
                    Want to keep track of all your bookings automatically?
                </p>
                <p style={{ color: '#4ecca3', fontSize: 13 }}>
                    Create a free account and get 15% off every booking!
                </p>
            </div>
        </>
    );
}
