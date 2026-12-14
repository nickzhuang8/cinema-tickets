USE cinema_tickets;

INSERT INTO movies (title, genre, duration, rating, description) VALUES
('Inception', 'Sci-Fi', 148, 'PG-13', 'A thief steals corporate secrets through dream-sharing technology.'),
('The Dark Knight', 'Action', 152, 'PG-13', 'Batman faces the Joker in a battle for Gothams soul.'),
('Interstellar', 'Sci-Fi', 169, 'PG-13', 'Explorers travel through a wormhole to save humanity.'),
('Pulp Fiction', 'Crime', 154, 'R', 'Interconnected tales of violence and redemption.'),
('The Matrix', 'Sci-Fi', 136, 'R', 'A programmer discovers reality is a simulation.'),
('The Shawshank Redemption', 'Drama', 142, 'R', 'Two imprisoned men find redemption over decades.'),
('Forrest Gump', 'Drama', 142, 'PG-13', 'A simple man witnesses major historical events.'),
('Gladiator', 'Action', 155, 'R', 'A betrayed general seeks vengeance in the arena.');

INSERT INTO screens (name, total_rows, seats_per_row, total_seats) VALUES
('Screen 1', 10, 15, 150),
('Screen 2', 8, 12, 96),
('Screen 3', 6, 10, 60);

INSERT INTO showtimes (movie_id, screen_id, start_time, price, is_active) VALUES
(1, 1, '2027-07-10 14:00:00', 12.00, 1),
(1, 1, '2027-07-10 19:00:00', 14.00, 1),
(2, 2, '2027-07-10 15:30:00', 11.50, 1),
(2, 2, '2027-07-10 21:00:00', 13.00, 1),
(3, 1, '2027-07-11 18:00:00', 13.00, 1),
(3, 3, '2027-07-11 20:30:00', 11.00, 1),
(4, 3, '2027-07-10 17:00:00', 10.00, 1),
(5, 2, '2027-07-11 14:00:00', 11.00, 1),
(6, 3, '2027-07-12 16:00:00', 10.50, 1),
(7, 2, '2027-07-12 18:00:00', 10.00, 1),
(8, 1, '2027-07-12 20:00:00', 13.50, 1);