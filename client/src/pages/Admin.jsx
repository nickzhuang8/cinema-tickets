import { useState } from 'react';
import MoviesTab from './admin/MoviesTab';
import ScreensTab from './admin/ScreensTab';
import ShowtimesTab from './admin/Showtimes';
import BookingsTab from './admin/BookingsTab';
import StatsTab from './admin/StatsTab';

export default function Admin() {
    const [tab, setTab] = useState('movies');
    const tabs = ['movies', 'screens', 'showtimes', 'bookings', 'stats'];

    return (
        <>
            <div className="tabs">
                {tabs.map(t => <button key={t} className={`tab ${tab === t ? 'active' : ''}`} onClick={() => setTab(t)}>{t.charAt(0).toUpperCase() + t.slice(1)}</button>)}
            </div>
            {tab === 'movies' && <MoviesTab />}
            {tab === 'screens' && <ScreensTab />}
            {tab === 'showtimes' && <ShowtimesTab />}
            {tab === 'bookings' && <BookingsTab />}
            {tab === 'stats' && <StatsTab />}
        </>
    );
}
