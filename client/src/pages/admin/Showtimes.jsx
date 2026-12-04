import { useState, useEffect } from 'react';
import { api } from '../../api';
import { useNotify } from '../../components/Notification';

export default function ShowtimesTab() {
    const [showtimes, setShowtimes] = useState([]);
    const [movies, setMovies] = useState([]);
    const [screens, setScreens] = useState([]);
    const [form, setForm] = useState({ movie_id: '', screen_id: '', start_time: '', price: '12' });
    const notify = useNotify();

    useEffect(() => { load(); }, []);
    async function load() {
        setShowtimes(await api.getShowtimes({ future: 'false' }));
        setMovies(await api.getMovies());
        setScreens(await api.getScreens());
    }

    async function submit(e) {
        e.preventDefault();
        try {
            const res = await api.createShowtime({ movie_id: parseInt(form.movie_id), screen_id: parseInt(form.screen_id), start_time: form.start_time, price: parseFloat(form.price) });
            notify(`Showtime added! ${res.seats_generated} seats generated.`);
            setForm({ movie_id: '', screen_id: '', start_time: '', price: '12' }); load();
        } catch (err) { notify(err.error || 'Failed', 'error'); }
    }

    async function del(id) {
        if (!window.confirm('Delete showtime and all seats/bookings?')) return;
        await api.deleteShowtime(id); notify('Deleted'); load();
    }

    return (
        <>
            <form className="admin-form" onSubmit={submit}>
                <h3>Add Showtime</h3>
                <div className="form-group"><label>Movie *</label><select required value={form.movie_id} onChange={e => setForm({ ...form, movie_id: e.target.value })}><option value="">Select</option>{movies.map(m => <option key={m.id} value={m.id}>{m.title} ({m.duration}min)</option>)}</select></div>
                <div className="form-group"><label>Screen *</label><select required value={form.screen_id} onChange={e => setForm({ ...form, screen_id: e.target.value })}><option value="">Select</option>{screens.map(s => <option key={s.id} value={s.id}>{s.name} ({s.total_seats} seats)</option>)}</select></div>
                <div className="form-group"><label>Start Time *</label><input required type="datetime-local" value={form.start_time} onChange={e => setForm({ ...form, start_time: e.target.value })} /></div>
                <div className="form-group"><label>Price ($) *</label><input required type="number" min="0" step="0.50" value={form.price} onChange={e => setForm({ ...form, price: e.target.value })} /></div>
                <button className="btn btn-green" type="submit">Add Showtime (auto-generates seats)</button>
            </form>
            <table className="admin-table">
                <thead><tr><th>ID</th><th>Movie</th><th>Screen</th><th>Time</th><th>Price</th><th>Action</th></tr></thead>
                <tbody>
                    {showtimes.map((s, index) => <tr key={s.id}><td>{index+1}</td><td>{s.movie_title}</td><td>{s.screen_name}</td><td>{new Date(s.start_time).toLocaleString()}</td><td>${s.price.toFixed(2)}</td><td><button className="btn-sm danger" onClick={() => del(s.id)}>Delete</button></td></tr>)}
                </tbody>
            </table>
        </>
    );
}
