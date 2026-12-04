import { useState, useEffect } from 'react';
import { api } from '../../api';

export default function StatsTab() {
    const [stats, setStats] = useState({});
    useEffect(() => { api.getStats().then(setStats); }, []);

    return (
        <div className="stats-grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))' }}>
            <div className="stat-card"><div className="number">{stats.totalBookings || 0}</div><div className="label">Total Bookings</div></div>
            <div className="stat-card"><div className="number">{stats.confirmedBookings || 0}</div><div className="label">Confirmed</div></div>
            <div className="stat-card"><div className="number">{stats.cancelledBookings || 0}</div><div className="label">Cancelled</div></div>
            <div className="stat-card"><div className="number">${Number(stats.totalRevenue || 0).toFixed(2)}</div><div className="label">Revenue</div></div>
            <div className="stat-card"><div className="number">{stats.totalSeatsSold || 0}</div><div className="label">Seats Sold</div></div>
        </div>
    );
}
