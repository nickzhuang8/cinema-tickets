-- Run this in MySQL Command Line Client!!!!!!!!!!
-- Copy and paste the entire contents!!!!!!!!!

CREATE DATABASE IF NOT EXISTS cinema_tickets
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE cinema_tickets;

CREATE TABLE IF NOT EXISTS movies (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    genre VARCHAR(100) NOT NULL,
    duration INT NOT NULL,
    rating VARCHAR(10) DEFAULT NULL,
    description TEXT DEFAULT NULL,
    is_active TINYINT(1) DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS screens (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    total_rows INT NOT NULL,
    seats_per_row INT NOT NULL,
    total_seats INT NOT NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS showtimes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    movie_id INT NOT NULL,
    screen_id INT NOT NULL,
    start_time DATETIME NOT NULL,
    price FLOAT NOT NULL,
    is_active TINYINT(1) DEFAULT 1,
    FOREIGN KEY (movie_id) REFERENCES movies(id) ON DELETE CASCADE,
    FOREIGN KEY (screen_id) REFERENCES screens(id) ON DELETE CASCADE,
    INDEX idx_start_time (start_time)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS tickets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    showtime_id INT NOT NULL,
    customer_name VARCHAR(200) NOT NULL,
    customer_email VARCHAR(200) DEFAULT NULL,
    seat_codes VARCHAR(500) NOT NULL,
    seat_count INT NOT NULL,
    total_price FLOAT NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'confirmed',
    booking_ref VARCHAR(20) NOT NULL UNIQUE,
    booked_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    cancelled_at DATETIME DEFAULT NULL,
    booked_by VARCHAR(100) DEFAULT 'staff',
    FOREIGN KEY (showtime_id) REFERENCES showtimes(id) ON DELETE CASCADE,
    INDEX idx_ref (booking_ref),
    INDEX idx_status (status)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS seats (
    id INT AUTO_INCREMENT PRIMARY KEY,
    showtime_id INT NOT NULL,
    row_letter VARCHAR(1) NOT NULL,
    seat_number INT NOT NULL,
    seat_code VARCHAR(5) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'available',
    ticket_id INT DEFAULT NULL,
    FOREIGN KEY (showtime_id) REFERENCES showtimes(id) ON DELETE CASCADE,
    FOREIGN KEY (ticket_id) REFERENCES tickets(id) ON DELETE SET NULL,
    UNIQUE KEY uq_showtime_seat (showtime_id, seat_code),
    INDEX idx_status (showtime_id, status)
) ENGINE=InnoDB;

