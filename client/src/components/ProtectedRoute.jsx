import { Navigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export function RequireAuth({ children }) {
    const { isLoggedIn, loading } = useAuth();
    if (loading) return <p className="empty">Loading...</p>;
    if (!isLoggedIn) return <Navigate to="/login" replace />;
    return children;
}

export function RequireStaff({ children }) {
    const { isStaff, isLoggedIn, loading } = useAuth();
    if (loading) return <p className="empty">Loading...</p>;
    if (!isLoggedIn) return <Navigate to="/login" replace />;
    if (!isStaff) return <Navigate to="/" replace />;
    return children;
}
