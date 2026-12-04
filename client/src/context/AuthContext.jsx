import { createContext, useContext, useState, useEffect } from 'react';

const AuthContext = createContext();

export function AuthProvider({ children }) {
    const [user, setUser] = useState(null);
    const [token, setToken] = useState(localStorage.getItem('token'));
    const [loading, setLoading] = useState(!!localStorage.getItem('token'));

    useEffect(() => {
        if (token) {
            fetch('/api/auth/me', { headers: { 'Authorization': 'Bearer ' + token } })
                .then(res => res.ok ? res.json() : Promise.reject())
                .then(data => { setUser(data); setLoading(false); })
                .catch(() => { logout(); setLoading(false); });
        }
    }, []);

    function login(tokenValue, userData) {
        localStorage.setItem('token', tokenValue);
        setToken(tokenValue);
        setUser(userData);
    }

    function logout() {
        localStorage.removeItem('token');
        setToken(null);
        setUser(null);
    }

    const isStaff = user?.role === 'staff';
    const isCustomer = user?.role === 'customer';
    const isLoggedIn = !!user;

    return (
        <AuthContext.Provider value={{ user, token, isStaff, isCustomer, isLoggedIn, loading, login, logout }}>
            {!loading && children}
        </AuthContext.Provider>
    );
}

export function useAuth() { return useContext(AuthContext); }
