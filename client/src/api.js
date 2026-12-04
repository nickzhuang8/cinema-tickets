const BASE = '/api';

function getToken() {
    return localStorage.getItem('token');
}

async function req(path, options = {}) {
    const token = getToken();
    const headers = { 'Content-Type': 'application/json' };
    if (token) headers['Authorization'] = 'Bearer ' + token;

    const res = await fetch(BASE + path, { headers, ...options });
    const data = await res.json();
    if (!res.ok) throw { status: res.status, ...data };
    return data;
}

export const api = {
    // Auth
    login: (d) => req('/auth/login', { method: 'POST', body: JSON.stringify(d) }),
    register: (d) => req('/auth/register', { method: 'POST', body: JSON.stringify(d) }),
    getMe: () => req('/auth/me'),
    seedStaff: () => req('/auth/seed-staff', { method: 'POST' }),

    // Movies
    getMovies: (p) => req('/movies' + (p ? '?' + new URLSearchParams(p) : '')),
    getGenres: () => req('/movies/genres'),
    createMovie: (d) => req('/movies', { method: 'POST', body: JSON.stringify(d) }),
    updateMovie: (id, d) => req(`/movies/${id}`, { method: 'PUT', body: JSON.stringify(d) }),
    deleteMovie: (id) => req(`/movies/${id}`, { method: 'DELETE' }),

    // Screens
    getScreens: () => req('/screens'),
    createScreen: (d) => req('/screens', { method: 'POST', body: JSON.stringify(d) }),
    deleteScreen: (id) => req(`/screens/${id}`, { method: 'DELETE' }),

    // Showtimes
    getShowtimes: (p) => req('/showtimes' + (p ? '?' + new URLSearchParams(p) : '')),
    getSeats: (id) => req(`/showtimes/${id}/seats`),
    createShowtime: (d) => req('/showtimes', { method: 'POST', body: JSON.stringify(d) }),
    deleteShowtime: (id) => req(`/showtimes/${id}`, { method: 'DELETE' }),

    // Bookings
    getBookings: (p) => req('/bookings' + (p ? '?' + new URLSearchParams(p) : '')),
    createBooking: (d) => req('/bookings', { method: 'POST', body: JSON.stringify(d) }),
    cancelBooking: (id) => req(`/bookings/${id}/cancel`, { method: 'PUT' }),

    // Stats
    getStats: () => req('/stats'),

    // Booking lookup (public)
    getBookingByRef: (ref) => req(`/bookings/ref/${ref}`),
    cancelByRef: (d) => req('/bookings/cancel-by-ref', { method: 'PUT', body: JSON.stringify(d) }),

};
