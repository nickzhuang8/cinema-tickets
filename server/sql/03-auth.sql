USE cinema_tickets;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    email VARCHAR(200) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'customer',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- Create default staff account (password: admin123)
-- Hash generated using werkzeug.security.generate_password_hash
INSERT INTO users (username, email, password_hash, role) 
VALUES ('admin', 'admin@example.com', 'scrypt:32768:8:1$5wCvRESRE43b1RVo$b154fd6b57f4a6685116006e97c6ff3f5e9027457ce3053af220b3c486da140231d91cce2557b55300ffbb84710ef7edeee2879bfebabe84bc1782e3643f6c28', 'staff');