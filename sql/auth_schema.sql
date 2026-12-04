USE cinema_tickets;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    email VARCHAR(200) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'customer',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- Create a default staff account (password: admin123)
-- The hash below is for 'admin123' using werkzeug's generate_password_hash
-- You will generate this properly when you first run the app
-- For now, register via the UI or use the seed route
