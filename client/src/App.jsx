import { Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import SeatMap from './pages/SeatMap';
import Admin from './pages/Admin';
import Login from './pages/Login';
import Register from './pages/Register';
import LookupBooking from './pages/LookupBooking';
import { useAuth } from './context/AuthContext';

export default function App() {
    const { isStaff } = useAuth();

    return (
        <Routes>
            {/* Auth pages */}
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<Register />} />

            {/* Main app - accessible by everyone */}
            <Route element={<Layout />}>
                <Route path="/" element={<Dashboard />} />
                <Route path="/book/:showtimeId" element={<SeatMap />} />
                <Route path="/lookup" element={<LookupBooking />} />
                {isStaff && <Route path="/admin" element={<Admin />} />}
            </Route>
        </Routes>
    );
}
