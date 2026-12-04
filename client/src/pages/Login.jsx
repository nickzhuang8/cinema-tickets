import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { api } from '../api';
import { useAuth } from '../context/AuthContext';
import { useNotify } from '../components/Notification';

export default function Login() {
    const [username, setUsername] = useState('');
    const [password, setPassword] = useState('');
    const [loading, setLoading] = useState(false);
    const { login } = useAuth();
    const navigate = useNavigate();
    const notify = useNotify();

    async function handleSubmit(e) {
        e.preventDefault();
        if (!username || !password) { notify('Fill in all fields', 'error'); return; }
        setLoading(true);
        try {
            const res = await api.login({ username, password });
            login(res.token, res.user);
            notify(`Welcome back, ${res.user.username}!`);
            navigate('/');
        } catch (err) {
            notify(err.error || 'Login failed', 'error');
        }
        setLoading(false);
    }

    return (
        <div className="container">
            <div className="booking-panel" style={{ marginTop: 60 }}>
                <h1 style={{ color: '#e94560', textAlign: 'center', marginBottom: 5 }}>Cinema Tickets</h1>
                <p style={{ color: '#aaa', textAlign: 'center', marginBottom: 20 }}>Sign in to continue</p>
                <form onSubmit={handleSubmit}>
                    <div className="form-group">
                        <label>Username</label>
                        <input value={username} onChange={e => setUsername(e.target.value)} placeholder="Enter username" autoFocus />
                    </div>
                    <div className="form-group">
                        <label>Password</label>
                        <input type="password" value={password} onChange={e => setPassword(e.target.value)} placeholder="Enter password" />
                    </div>
                    <button className="btn btn-primary" type="submit" disabled={loading} style={{ marginTop: 10 }}>
                        {loading ? 'Signing in...' : 'Sign In'}
                    </button>
                </form>
                <p style={{ textAlign: 'center', marginTop: 16, fontSize: 13, color: '#aaa' }}>
                    No account? <Link to="/register" style={{ color: '#4ecca3' }}>Register here</Link>
                </p>
            </div>
        </div>
    );
}
