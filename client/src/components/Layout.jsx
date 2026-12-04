import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function Layout() {
    const { user, isStaff, isLoggedIn, logout } = useAuth();
    const navigate = useNavigate();

    return (
        <div className="container">
            <h1 style={{ textAlign: 'center', color: '#e94560', marginBottom: 5 }}>Cinema Tickets</h1>
            <p style={{ textAlign: 'center', color: '#aaa', marginBottom: 15 }}>
                {isLoggedIn
                    ? <>Logged in as <strong style={{ color: '#4ecca3' }}>{user.username}</strong> <span style={{ color: '#666' }}>({user.role})</span> - <span style={{ color: '#4ecca3' }}>15% member discount active</span></>
                    : <>Browsing as guest - <span style={{ color: '#4ecca3' }}>Register for 15% off all bookings!</span></>
                }
            </p>
            <nav className="nav">
                <NavLink to="/" className={({ isActive }) => isActive ? 'active' : ''}>Showtimes</NavLink>
                {isLoggedIn && <NavLink to="/" className={({ isActive }) => isActive ? 'active' : ''} end>My Bookings</NavLink>}
                {!isLoggedIn && <NavLink to="/lookup" className={({ isActive }) => isActive ? 'active' : ''}>Find Booking</NavLink>}
                {isStaff && <NavLink to="/admin" className={({ isActive }) => isActive ? 'active' : ''}>Admin</NavLink>}
                {isLoggedIn
                    ? <button onClick={() => { logout(); navigate('/'); }} style={{ padding: '8px 20px', borderRadius: 6, border: '1px solid #e94560', background: 'transparent', color: '#e94560', cursor: 'pointer', fontSize: 14 }}>Logout</button>
                    : <NavLink to="/login" className={({ isActive }) => isActive ? 'active' : ''}>Login</NavLink>
                }
            </nav>
            <Outlet />
        </div>
    );
}
