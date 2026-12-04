import { useState, useEffect } from 'react';
import { api } from '../../api';
import { useNotify } from '../../components/Notification';

export default function MoviesTab() {
    const [movies, setMovies] = useState([]);
    const [form, setForm] = useState({ title: '', genre: '', duration: '', rating: '', description: '' });
    const notify = useNotify();

    useEffect(() => { load(); }, []);
    async function load() { setMovies(await api.getMovies({ active: 'false' })); }

    async function submit(e) {
        e.preventDefault();
        try {
            await api.createMovie({ ...form, duration: parseInt(form.duration) });
            notify('Movie added!'); setForm({ title: '', genre: '', duration: '', rating: '', description: '' }); load();
        } catch (err) { notify(err.error || 'Failed', 'error'); }
    }

async function deactivate(id) {
    if (!window.confirm('Deactivate this movie? It will be hidden from showtimes but data is preserved.')) return;
    await api.updateMovie(id, { is_active: 0 });
    notify('Movie deactivated');
    load();
}

async function reactivate(id) {
    await api.updateMovie(id, { is_active: 1 });
    notify('Movie reactivated');
    load();
}

async function permanentDelete(id) {
    if (!window.confirm('PERMANENTLY DELETE this movie?')) return;
    if (!window.confirm('Are you absolutely sure?')) return;
    try {
        await api.deleteMovie(id);
        notify('Movie permanently deleted');
        load();
    } catch (err) {
        notify(err.error || 'Delete failed', 'error');
    }
}


    return (
        <>
            <form className="admin-form" onSubmit={submit}>
                <h3>Add Movie</h3>
                <div className="form-group"><label>Title *</label><input required value={form.title} onChange={e => setForm({ ...form, title: e.target.value })} /></div>
                <div className="form-group"><label>Genre *</label><input required value={form.genre} onChange={e => setForm({ ...form, genre: e.target.value })} placeholder="e.g. Sci-Fi" /></div>
                <div className="form-group"><label>Duration (min) *</label><input required type="number" min="1" value={form.duration} onChange={e => setForm({ ...form, duration: e.target.value })} /></div>
                <div className="form-group"><label>Rating</label><select value={form.rating} onChange={e => setForm({ ...form, rating: e.target.value })}><option value="">-</option><option>G</option><option>PG</option><option>PG-13</option><option>R</option></select></div>
                <div className="form-group"><label>Description</label><textarea style={{ width: '100%', padding: 9, background: '#0f3460', border: '1px solid #1a4a7a', borderRadius: 7, color: '#eee', minHeight: 60 }} value={form.description} onChange={e => setForm({ ...form, description: e.target.value })} /></div>
                <button className="btn btn-green" type="submit">Add Movie</button>
            </form>
            <table className="admin-table">
                <thead><tr><th>ID</th><th>Title</th><th>Genre</th><th>Duration</th><th>Rating</th><th>Status</th><th>Action</th></tr></thead>
                <tbody>
                    {movies.map((m, index) => <tr key={m.id}><td>{index+1}</td><td>{m.title}</td><td>{m.genre}</td><td>{m.duration}min</td><td>{m.rating || '-'}</td><td>{m.is_active ? 'Active' : 'Inactive'}</td><td>
    {m.is_active ? (
        <>
            <button className="btn-sm warn" onClick={() => deactivate(m.id)}>
                Deactivate
            </button>
            <button className="btn-sm danger" onClick={() => permanentDelete(m.id)}>
                Delete
            </button>
        </>
    ) : (
        <>
            <button className="btn-sm" style={{background:'#4ecca3', color:'#1a1a2e'}} onClick={() => reactivate(m.id)}>
                Reactivate
            </button>
            <button className="btn-sm danger" onClick={() => permanentDelete(m.id)}>
                Delete
            </button>
        </>
    )}
</td></tr>)}
                </tbody>
            </table>
        </>
    );
}
