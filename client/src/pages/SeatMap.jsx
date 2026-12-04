import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { api } from '../api';
import { useNotify } from '../components/Notification';
import { useAuth } from '../context/AuthContext';

export default function SeatMap() {
    const { showtimeId } = useParams();
    const [showtime, setShowtime] = useState(null);
    const [seats, setSeats] = useState([]);
    const [selected, setSelected] = useState([]);
    const [name, setName] = useState('');
    const [email, setEmail] = useState('');
    const [loading, setLoading] = useState(false);
    const notify = useNotify();
    const { isLoggedIn } = useAuth();
    const discount = isLoggedIn ? 0.15 : 0;

    useEffect(() => { loadSeats(); }, [showtimeId]);

    async function loadSeats() {
        try {
            const data = await api.getSeats(showtimeId);
            setShowtime(data.showtime);
            setSeats(data.seats);
            setSelected([]);
        } catch (e) { notify('Failed to load', 'error'); }
    }

    function toggle(code) {
        setSelected(prev => prev.includes(code) ? prev.filter(c => c !== code) : [...prev, code]);
    }

    async function book() {
        if (!name.trim()) { notify('Enter customer name', 'error'); return; }
        if (!selected.length) { notify('Select seats', 'error'); return; }
        setLoading(true);
        try {
            const body = { showtimeId: parseInt(showtimeId), customerName: name, seatCodes: selected };
            if (email) body.customerEmail = email;
            const res = await api.createBooking(body);
            notify(`Booked! Ref: ${res.booking_ref}`);
            setName(''); setEmail(''); loadSeats();
        } catch (e) {
            if (e.status === 409) { notify(`Taken: ${(e.unavailableSeats || []).join(', ')}`, 'error'); loadSeats(); }
            else notify(e.error || 'Failed', 'error');
        }
        setLoading(false);
    }

    if (!showtime) return <p className="empty">Loading...</p>;

    const seatMap = {};
    seats.forEach(s => { seatMap[s.seat_code] = s.status; });
    const price = showtime.price;
    const total = selected.length * price;

    return (
        <>
            <Link to="/" className="back-link">Back to Dashboard</Link>
            <div style={{ textAlign: 'center', marginBottom: 20 }}>
                <h2 style={{ color: '#e94560' }}>{showtime.movie_title}</h2>
                <p style={{ color: '#aaa', fontSize: 14 }}>{showtime.screen_name} | {new Date(showtime.start_time).toLocaleString()} | ${price.toFixed(2)}/seat</p>
            </div>

            <div className="screen-bar"></div>
            <div className="screen-label">screen</div>

            <div className="seat-grid">
                {Array.from({ length: showtime.total_rows }, (_, r) => {
                    const letter = String.fromCharCode(65 + r);
                    return (
                        <div className="seat-row" key={letter}>
                            <div className="row-label">{letter}</div>
                            {Array.from({ length: showtime.seats_per_row }, (_, s) => {
                                const code = `${letter}${s + 1}`;
                                const status = seatMap[code] || 'available';
                                const isSel = selected.includes(code);
                                let cls = 'seat ';
                                if (status === 'booked') cls += 'booked';
                                else if (isSel) cls += 'selected';
                                else cls += 'available';
                                return <button key={code} className={cls} onClick={() => status === 'available' && toggle(code)} disabled={status === 'booked'}>{s + 1}</button>;
                            })}
                        </div>
                    );
                })}
            </div>

            <div className="legend">
                <div className="legend-item"><div className="legend-box" style={{ background: '#0f3460', border: '1px solid #1a4a7a' }}></div> Available</div>
                <div className="legend-item"><div className="legend-box" style={{ background: '#4ecca3' }}></div> Selected</div>
                <div className="legend-item"><div className="legend-box" style={{ background: '#e94560', opacity: 0.5 }}></div> Booked</div>
            </div>

            <div className="booking-panel">
                <h3>Book Tickets</h3>
                <div className="seat-tags">
                    {selected.length === 0 ? <span style={{ color: '#555', fontStyle: 'italic', fontSize: 13 }}>Click seats to select</span> : selected.map(c => <span className="seat-tag" key={c}>{c}</span>)}
                </div>
                <div className="form-group"><label>Customer Name *</label><input value={name} onChange={e => setName(e.target.value)} placeholder="Enter name" /></div>
                <div className="form-group"><label>Email (optional)</label><input value={email} onChange={e => setEmail(e.target.value)} placeholder="For confirmation" /></div>
                <div className="summary">
                    <div className="summary-row"><span>Seats:</span><span>{selected.length}</span></div>
                    <div className="summary-row"><span>Price/seat:</span><span>${price.toFixed(2)}</span></div>
                    {discount > 0 && (
                        <div className="summary-row" style={{ color: '#4ecca3' }}>
                            <span>Member discount (15%):</span>
                            <span>-${(selected.length * price * discount).toFixed(2)}</span>
                        </div>
                    )}
                    <div className="summary-row total">
                        <span>Total:</span>
                        <span>${(selected.length * price * (1 - discount)).toFixed(2)}</span>
                    </div>
                    {!isLoggedIn && selected.length > 0 && (
                        <p style={{ color: '#f39c12', fontSize: 12, marginTop: 8, textAlign: 'center' }}>
                        Register for an account to save ${(selected.length * price * 0.15).toFixed(2)} (15% off)!
                        </p>
                    )}
                </div>
                <button className="btn btn-primary" onClick={book} disabled={!selected.length || loading}>{loading ? 'Processing...' : 'Confirm Booking'}</button>
            </div>
        </>
    );
}
