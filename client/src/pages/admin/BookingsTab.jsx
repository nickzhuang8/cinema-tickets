import { useState, useEffect } from 'react';
import { api } from '../../api';
import { useNotify } from '../../components/Notification';

export default function BookingsTab() {
    const [bookings, setBookings] = useState([]);
    const [filter, setFilter] = useState('');
    const notify = useNotify();

    useEffect(() => { load(); }, [filter]);
    async function load() { setBookings(await api.getBookings(filter ? { status: filter } : undefined)); }

    async function cancel(id) {
        if (!window.confirm('Cancel?')) return;
        try { await api.cancelBooking(id); notify('Cancelled'); load(); }
        catch (e) { notify(e.error || 'Failed', 'error'); }
    }

    return (
        <>
            <div className="filter-bar" style={{ marginBottom: 16 }}>
                <label>Status: </label>
                <select value={filter} onChange={e => setFilter(e.target.value)}>
                    <option value="">All</option>
                    <option value="confirmed">Confirmed</option>
                    <option value="cancelled">Cancelled</option>
                </select>
            </div>
            <table className="admin-table">
                <thead><tr><th>Ref</th><th>Movie</th><th>Customer</th><th>Seats</th><th>Total</th><th>Status</th><th>Action</th></tr></thead>
                <tbody>
                    {bookings.map(b => <tr key={b.id}>
                        <td style={{ fontFamily: 'monospace', color: '#4ecca3' }}>{b.booking_ref}</td>
                        <td>{b.movie_title}</td><td>{b.customer_name}</td><td>{b.seat_codes}</td><td>${b.total_price.toFixed(2)}</td>
                        <td style={{ color: b.status === 'confirmed' ? '#4ecca3' : '#e94560' }}>{b.status}</td>
                        <td>{b.status === 'confirmed' && <button className="btn-sm danger" onClick={() => cancel(b.id)}>Cancel</button>}</td>
                    </tr>)}
                </tbody>
            </table>
        </>
    );
}
