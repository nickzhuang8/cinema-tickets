import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../api';
import { useAuth } from '../context/AuthContext';
import { useNotify } from '../components/Notification';

export default function Dashboard() {
    const [showtimes, setShowtimes] = useState([]);
    const [bookings, setBookings] = useState([]);
    const [stats, setStats] = useState({});
    const [genres, setGenres] = useState([]);
    const [screens, setScreens] = useState([]);
    const [filters, setFilters] = useState({ genre: '', screen: '', date: '', sort: 'time' });
    const [search, setSearch] = useState('');
    const { isLoggedIn, isStaff } = useAuth();
    const notify = useNotify();

    useEffect(() => {
        loadShowtimes();
        api.getGenres().then(setGenres).catch(() => {});
        api.getScreens().then(setScreens).catch(() => {});

        // Only load bookings if logged in (guests cant see booking history)
        if (isLoggedIn) {
            api.getBookings({ status: 'confirmed' }).then(setBookings).catch(() => {});
        }

        // Only load stats if staff
        if (isStaff) {
            api.getStats().then(setStats).catch(() => {});
        }
    }, []);

    async function loadShowtimes() {
        try {
            const st = await api.getShowtimes();
            setShowtimes(st);
        } catch (e) {
            notify('Failed to load showtimes', 'error');
        }
    }

    function filtered() {
        let list = [...showtimes];
        if (search.trim()){
            list = list.filter(s => s.movie_title.toLowerCase().includes(search.toLowerCase()));
        }

        // Below are the filters for the dropdown menu
        if (filters.genre) list = list.filter(s => s.genre === filters.genre);
        if (filters.screen) list = list.filter(s => s.screen_id === parseInt(filters.screen));
        if (filters.date) {
            const now = new Date();
            const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
            const tom = new Date(today); tom.setDate(tom.getDate() + 1);
            const week = new Date(today); week.setDate(week.getDate() + 7);
            list = list.filter(s => {
                const d = new Date(s.start_time);
                if (filters.date === 'today') return d >= today && d < tom;
                if (filters.date === 'tomorrow') { const d2 = new Date(tom); d2.setDate(d2.getDate() + 1); return d >= tom && d < d2; }
                if (filters.date === 'week') return d >= today && d < week;
                return true;
            });
        }
        if (filters.sort === 'price-low') list.sort((a, b) => a.price - b.price);
        else if (filters.sort === 'price-high') list.sort((a, b) => b.price - a.price);
        else if (filters.sort === 'title') list.sort((a, b) => a.movie_title.localeCompare(b.movie_title));
        else list.sort((a, b) => new Date(a.start_time) - new Date(b.start_time));
        return list;
    }

    async function cancel(id) {
        if (!window.confirm('Cancel this booking?')) return;
        try {
            await api.cancelBooking(id);
            notify('Cancelled');
            api.getBookings({ status: 'confirmed' }).then(setBookings).catch(() => {});
            if (isStaff) api.getStats().then(setStats).catch(() => {});
        } catch (e) {
            notify(e.error || 'Failed', 'error');
        }
    }

    return (
        <>
            {/* Guest banner - only shown when not logged in */}
            {!isLoggedIn && (
                <div style={{ textAlign: 'center', padding: 20, background: '#16213e', borderRadius: 10, border: '1px solid #0f3460', marginBottom: 30 }}>
                    <p style={{ color: '#f39c12', marginBottom: 8, fontWeight: 'bold' }}>Browsing as guest</p>
                    <p style={{ color: '#aaa', fontSize: 13 }}>
                        Register for a free account to get <strong style={{ color: '#4ecca3' }}>15% off</strong> all bookings and track your booking history!
                    </p>
                    <Link to="/register" className="btn btn-green" style={{ display: 'inline-block', width: 'auto', padding: '8px 24px', marginTop: 10, fontSize: 13 }}>
                        Register Now
                    </Link>
                </div>
            )}

            {/* Stats - only shown to staff */}
            {isStaff && (
                <div className="stats-grid">
                    <div className="stat-card"><div className="number">{stats.confirmedBookings || 0}</div><div className="label">Bookings</div></div>
                    <div className="stat-card"><div className="number">{stats.totalSeatsSold || 0}</div><div className="label">Seats Sold</div></div>
                    <div className="stat-card"><div className="number">${Number(stats.totalRevenue || 0).toFixed(2)}</div><div className="label">Revenue</div></div>
                    <div className="stat-card"><div className="number">{stats.cancelledBookings || 0}</div><div className="label">Cancelled</div></div>
                </div>
            )}
            {/* Search bar - shown to all */}
            <div style={{ flex: 1, minWidth: 180 }}>
                <label>Filter: </label>
                <input
                    type="text"
                    value={search}
                    onChange={e => setSearch(e.target.value)}
                    placeholder="Movie title..."
                    style={{ padding: '6px 10px', background: '#0f3460', color: '#eee', border: '1px solid #1a4a7a', borderRadius: 6, fontSize: 13, width: '100%' }}
                />
            </div>
            {/* Filter bar - shown to everyone */}
            <div className="filter-bar">
                <div><label>Genre: </label>
                    <select value={filters.genre} onChange={e => setFilters({ ...filters, genre: e.target.value })}>
                        <option value="">All</option>
                        {genres.map(g => <option key={g} value={g}>{g}</option>)}
                    </select>
                </div>
                <div><label>Screen: </label>
                    <select value={filters.screen} onChange={e => setFilters({ ...filters, screen: e.target.value })}>
                        <option value="">All</option>
                        {screens.map(s => <option key={s.id} value={s.id}>{s.name}</option>)}
                    </select>
                </div>
                <div><label>Date: </label>
                    <select value={filters.date} onChange={e => setFilters({ ...filters, date: e.target.value })}>
                        <option value="">All</option>
                        <option value="today">Today</option>
                        <option value="tomorrow">Tomorrow</option>
                        <option value="week">This Week</option>
                    </select>
                </div>
                <div><label>Sort: </label>
                    <select value={filters.sort} onChange={e => setFilters({ ...filters, sort: e.target.value })}>
                        <option value="time">By Time</option>
                        <option value="price-low">Price Low-High</option>
                        <option value="price-high">Price High-Low</option>
                        <option value="title">By Title</option>
                    </select>
                </div>
            </div>

            {/* Showtimes grid - shown to everyone */}
            <h2 className="section-title">Upcoming Showtimes</h2>
            <div className="grid">
                {filtered().length === 0 && <p className="empty">No showtimes match filters.</p>}
                {filtered().map(s => (
                    <div className="card" key={s.id}>
                        <h3>{s.movie_title}</h3>
                        <p className="info">
                            <span className="badge">{s.genre}</span>
                            <span className="badge">{s.rating || 'NR'}</span>
                            <span className="badge">{s.duration}min</span>
                        </p>
                        <p className="info">Screen: <span>{s.screen_name}</span></p>
                        <p className="info">Time: <span>{new Date(s.start_time).toLocaleString()}</span></p>
                        <p className="price">
                            ${s.price.toFixed(2)} / seat
                            {isLoggedIn && <span style={{ fontSize: '0.6em', color: '#4ecca3', marginLeft: 8 }}>15% off for you!</span>}
                        </p>
                        {s.available_seats === 0 ? (
                        <button className="btn" disabled style={{ background: '#555', color: '#888', cursor: 'not-allowed' }}>
                            Sold Out
                        </button>
                        ) : (
                        <Link to={`/book/${s.id}`} className="btn btn-primary">
                            Select Seats ({s.available_seats} left)
                        </Link>
                        )}
                    </div>
                ))}
            </div>

            {/* Bookings section - only shown when logged in */}
            {isLoggedIn && (
                <>
                    <h2 className="section-title">{isStaff ? 'All Active Bookings' : 'My Bookings'}</h2>
                    {bookings.length === 0 && <p className="empty">No active bookings.</p>}
                    {bookings.map(b => (
                        <div className="booking-item" key={b.id}>
                            <div>
                                <strong>{b.movie_title}</strong>
                                <div className="details">{b.customer_name} | Seats: {b.seat_codes} | ${b.total_price.toFixed(2)}</div>
                                <div className="ref">Ref: {b.booking_ref}</div>
                            </div>
                            <button className="btn-cancel" onClick={() => cancel(b.id)}>Cancel</button>
                        </div>
                    ))}
                </>
            )}

            {/* Prompt for guests to use lookup page */}
            {!isLoggedIn && (
                <div style={{ textAlign: 'center', marginTop: 30 }}>
                    <p style={{ color: '#aaa', fontSize: 13 }}>Already booked? <Link to="/lookup" style={{ color: '#4ecca3' }}>Look up your booking by reference</Link></p>
                </div>
            )}
        </>
    );
}

