import { useState, createContext, useContext } from 'react';

const Ctx = createContext();

export function NotificationProvider({ children }) {
    const [toast, setToast] = useState(null);
    const notify = (msg, type = 'success') => { setToast({ msg, type }); setTimeout(() => setToast(null), 4000); };
    return (
        <Ctx.Provider value={notify}>
            {children}
            {toast && <div className={`toast ${toast.type}`}>{toast.msg}</div>}
        </Ctx.Provider>
    );
}

export function useNotify() { return useContext(Ctx); }
