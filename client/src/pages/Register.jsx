import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { api } from '../api';
import { useAuth } from '../context/AuthContext';
import { useNotify } from '../components/Notification';

export default function Register() {
    const [username, setUsername] = useState('');
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [confirm, setConfirm] = useState('');
    const [loading, setLoading] = useState(false);
    const { login } = useAuth();
    const navigate = useNavigate();
    const notify = useNotify();

    async function handleSubmit(e) {
        e.preventDefault();
        if (!username || !email || !password) { notify('Fill in all fields', 'error'); return; }
        if (password !== confirm) { notify('Passwords do not match', 'error'); return; }
        if (password.length < 6) { notify('Password must be at least 6 characters', 'error'); return; }

        setLoading(true);
        try {
            const res = await api.register({ username, email, password });
            login(res.token, res.user);
            notify('Account created! Welcome.');
            navigate('/');
        } catch (err) {
            notify(err.error || 'Registration failed', 'error');
        }
        setLoading(false);
    }

    return (
        <div className="container">
            <div className="booking-panel" style={{ marginTop: 60 }}>
                <h1 style={{ color: '#e94560', textAlign: 'center', marginBottom: 5 }}>Create Account</h1>
                <p style={{ color: '#aaa', textAlign: 'center', marginBottom: 20 }}>Register as a customer</p>
                <form onSubmit={handleSubmit}>
                    <div className="form-group">
                        <label>Username *</label>
                        <input value={username} onChange={e => setUsername(e.target.value)} placeholder="Choose a username" autoFocus />
                    </div>
                    <div className="form-group">
                        <label>Email *</label>
                        <input type="email" value={email} onChange={e => setEmail(e.target.value)} placeholder="your@email.com" />
                    </div>
                    <div className="form-group">
                        <label>Password * (min 6 characters)</label>
                        <input type="password" value={password} onChange={e => setPassword(e.target.value)} placeholder="Create password" />
                    </div>
                    <div className="form-group">
                        <label>Confirm Password *</label>
                        <input type="password" value={confirm} onChange={e => setConfirm(e.target.value)} placeholder="Repeat password" />
                    </div>
                    <button className="btn btn-green" type="submit" disabled={loading} style={{ marginTop: 10 }}>
                        {loading ? 'Creating...' : 'Create Account'}
                    </button>
                </form>
                <p style={{ textAlign: 'center', marginTop: 16, fontSize: 13, color: '#aaa' }}>
                    Already have an account? <Link to="/login" style={{ color: '#4ecca3' }}>Sign in</Link>
                </p>
            </div>
        </div>
    );
}
