import { useState, useEffect } from 'react';
import { api } from '../../api';
import { useNotify } from '../../components/Notification';

export default function ScreensTab() {
    const [screens, setScreens] = useState([]);
    const [form, setForm] = useState({ name: '', total_rows: '10', seats_per_row: '15' });
    const notify = useNotify();

    useEffect(() => { load(); }, []);
    async function load() { setScreens(await api.getScreens()); }

    async function submit(e) {
        e.preventDefault();
        try {
            await api.createScreen({ name: form.name, total_rows: parseInt(form.total_rows), seats_per_row: parseInt(form.seats_per_row) });
            notify('Screen added!'); setForm({ name: '', total_rows: '10', seats_per_row: '15' }); load();
        } catch (err) { notify(err.error || 'Failed', 'error'); }
    }

    async function del(id) {
        if (!window.confirm('Delete screen and all associated data?')) return;
        await api.deleteScreen(id); notify('Deleted'); load();
    }

    return (
        <>
            <form className="admin-form" onSubmit={submit}>
                <h3>Add Screen</h3>
                <div className="form-group"><label>Name *</label><input required value={form.name} onChange={e => setForm({ ...form, name: e.target.value })} placeholder="e.g. Screen 4" /></div>
                <div className="form-group"><label>Rows * (max 26)</label><input required type="number" min="1" max="26" value={form.total_rows} onChange={e => setForm({ ...form, total_rows: e.target.value })} /></div>
                <div className="form-group"><label>Seats/Row *</label><input required type="number" min="1" max="30" value={form.seats_per_row} onChange={e => setForm({ ...form, seats_per_row: e.target.value })} /></div>
                <button className="btn btn-green" type="submit">Add Screen</button>
            </form>
            <table className="admin-table">
                <thead><tr><th>ID</th><th>Name</th><th>Rows</th><th>Seats/Row</th><th>Total</th><th>Action</th></tr></thead>
                <tbody>
                    {screens.map((s, index) => <tr key={s.id}><td>{index+1}</td><td>{s.name}</td><td>{s.total_rows}</td><td>{s.seats_per_row}</td><td>{s.total_seats}</td><td><button className="btn-sm danger" onClick={() => del(s.id)}>Delete</button></td></tr>)}
                </tbody>
            </table>
        </>
    );
}
