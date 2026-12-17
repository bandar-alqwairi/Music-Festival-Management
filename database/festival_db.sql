CREATE TABLE user_groups (
    group_id SERIAL PRIMARY KEY,
    name     VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE users (
    user_id    SERIAL PRIMARY KEY,
    name       VARCHAR(100) NOT NULL,
    email      VARCHAR(150) NOT NULL UNIQUE,
    password   VARCHAR(255) NOT NULL,
    group_id   INT NOT NULL REFERENCES user_groups(group_id),
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE festivals (
    festival_id SERIAL PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    location    VARCHAR(200),
    start_date  DATE NOT NULL,
    end_date    DATE NOT NULL,
    user_id     INT NOT NULL REFERENCES users(user_id) ON DELETE RESTRICT,
    CONSTRAINT chk_festival_dates CHECK (end_date >= start_date)
);

CREATE TABLE venues (
    venue_id    SERIAL PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    capacity    INT NOT NULL CHECK (capacity > 0),
    festival_id INT NOT NULL REFERENCES festivals(festival_id) ON DELETE CASCADE
);

CREATE TABLE artists (
    artist_id SERIAL PRIMARY KEY,
    name      VARCHAR(100) NOT NULL,
    genre     VARCHAR(50),
    country   VARCHAR(50)
);

CREATE TABLE performances (
    performance_id SERIAL PRIMARY KEY,
    start_time     TIMESTAMP NOT NULL,
    end_time       TIMESTAMP NOT NULL,
    venue_id       INT NOT NULL REFERENCES venues(venue_id)   ON DELETE CASCADE,
    artist_id      INT NOT NULL REFERENCES artists(artist_id) ON DELETE RESTRICT
);

CREATE TABLE ticket_types (
    ticket_type_id SERIAL PRIMARY KEY,
    name           VARCHAR(50) NOT NULL,
    price          NUMERIC(10,2) NOT NULL CHECK (price >= 0),
    quantity       INT NOT NULL CHECK (quantity >= 0),
    festival_id    INT NOT NULL REFERENCES festivals(festival_id) ON DELETE CASCADE
);

CREATE TABLE ticket_sales (
    sale_id        SERIAL PRIMARY KEY,
    quantity       INT NOT NULL CHECK (quantity > 0),
    sale_date      TIMESTAMPTZ DEFAULT now(),
    ticket_type_id INT NOT NULL REFERENCES ticket_types(ticket_type_id) ON DELETE RESTRICT,
    user_id        INT NOT NULL REFERENCES users(user_id)               ON DELETE RESTRICT
);

CREATE TABLE equipment (
    equipment_id SERIAL PRIMARY KEY,
    name         VARCHAR(100) NOT NULL,
    status       VARCHAR(50) DEFAULT 'active'
                 CHECK (status IN ('active', 'maintenance', 'inactive')),
    festival_id  INT NOT NULL REFERENCES festivals(festival_id) ON DELETE CASCADE
);

INSERT INTO user_groups (name) VALUES
    ('admin'), ('employee'), ('customer'), ('technical_staff');

INSERT INTO users (name, email, password, group_id) VALUES
    ('Bandar Mohammed', 'bandar@festival.com', '$2b$10$DutcGekOU5PIym.oFpnlSOZUcb.w19HsmHKlZCHSIWhoQ4O0J8cGO', 1),
    ('Mohamed Ali', 'mohamed@festival.com', '$2b$10$DutcGekOU5PIym.oFpnlSOZUcb.w19HsmHKlZCHSIWhoQ4O0J8cGO', 2),
    ('Khaled Nasser', 'khaled@festival.com', '$2b$10$DutcGekOU5PIym.oFpnlSOZUcb.w19HsmHKlZCHSIWhoQ4O0J8cGO', 2),
    ('Ibrahim Hassan', 'ibrahim@festival.com', '$2b$10$DutcGekOU5PIym.oFpnlSOZUcb.w19HsmHKlZCHSIWhoQ4O0J8cGO', 4),
    ('Omar Saeed', 'omar@festival.com', '$2b$10$DutcGekOU5PIym.oFpnlSOZUcb.w19HsmHKlZCHSIWhoQ4O0J8cGO', 3),
    ('Layla Mansour', 'layla@festival.com', '$2b$10$DutcGekOU5PIym.oFpnlSOZUcb.w19HsmHKlZCHSIWhoQ4O0J8cGO', 3);

INSERT INTO festivals (name, location, start_date, end_date, user_id) VALUES
    ('Summer Beats Festival', 'Limassol, Cyprus',   '2027-07-10', '2027-07-12', 1),
    ('Nicosia Rock Night',    'Nicosia, Cyprus',    '2027-08-05', '2027-08-06', 2),
    ('Sunset Jazz Days',      'Famagusta, Cyprus',  '2027-09-01', '2027-09-03', 3);

INSERT INTO venues (name, capacity, festival_id) VALUES
    ('Main Stage',    5000, 1),
    ('Beach Stage',   2000, 1),
    ('Rock Arena',    3500, 2),
    ('Garden Stage',  1500, 2),
    ('Jazz Club Hall', 800, 3),
    ('Open Air Stage',1200, 3);

INSERT INTO artists (name, genre, country) VALUES
    ('Luna Waves',      'Pop',   'UK'),
    ('Electric Storm',  'Rock',  'USA'),
    ('DJ Nova',         'EDM',   'Germany'),
    ('Blue Note Trio',  'Jazz',  'France'),
    ('Desert Echo',     'Folk',  'Turkey'),
    ('Iron Hawks',      'Metal', 'Sweden');

INSERT INTO performances (start_time, end_time, venue_id, artist_id) VALUES
    ('2027-07-10 20:00', '2027-07-10 22:00', 1, 1),
    ('2027-07-11 21:00', '2027-07-11 23:30', 1, 3),
    ('2027-07-10 18:00', '2027-07-10 19:30', 2, 5),
    ('2027-08-05 21:00', '2027-08-05 23:00', 3, 2),
    ('2027-08-06 21:00', '2027-08-06 23:00', 3, 6),
    ('2027-08-05 18:00', '2027-08-05 19:30', 4, 5),
    ('2027-09-01 20:00', '2027-09-01 22:00', 5, 4),
    ('2027-09-02 20:00', '2027-09-02 22:00', 5, 4);

INSERT INTO ticket_types (name, price, quantity, festival_id) VALUES
    ('General', 40.00, 3000, 1),
    ('VIP',    120.00,  300, 1),
    ('General', 35.00, 2000, 2),
    ('VIP',    100.00,  200, 2),
    ('General', 30.00,  600, 3),
    ('Premium',  80.00,  100, 3);

INSERT INTO ticket_sales (quantity, sale_date, ticket_type_id, user_id) VALUES
    (2, '2027-05-01 10:00', 1, 5),
    (1, '2027-05-02 12:30', 2, 5),
    (4, '2027-05-03 09:15', 1, 6),
    (2, '2027-05-04 16:45', 3, 6),
    (1, '2027-05-05 11:20', 4, 5),
    (3, '2027-05-06 14:00', 5, 6),
    (2, '2027-05-07 18:10', 6, 5),
    (5, '2027-05-08 13:00', 3, 5);

INSERT INTO equipment (name, status, festival_id) VALUES
    ('Main PA System',   'active',      1),
    ('LED Light Rig',    'active',      1),
    ('Stage Generator',  'maintenance', 2),
    ('Wireless Mics',    'active',      2),
    ('Mixing Console',   'inactive',    3),
    ('Fog Machines',     'active',      3);

UPDATE festivals SET location = 'Limassol Marina, Cyprus' WHERE festival_id = 1;

UPDATE equipment SET status = 'maintenance' WHERE equipment_id = 1;

UPDATE ticket_types SET price = 45.00 WHERE ticket_type_id = 1;

UPDATE artists SET genre = 'Pop / Electro' WHERE artist_id = 1;

UPDATE users SET email = 'khaled@festival.com' WHERE user_id = 3;

DELETE FROM ticket_sales WHERE sale_id = 8;

DELETE FROM performances WHERE performance_id = 8;

DELETE FROM equipment WHERE equipment_id = 6;

SELECT * FROM user_groups;
SELECT name, capacity FROM venues WHERE capacity > 2000;
SELECT name FROM users ORDER BY name;

CREATE OR REPLACE PROCEDURE add_performance(
    p_venue_id   INT,
    p_artist_id  INT,
    p_start_time TIMESTAMP,
    p_end_time   TIMESTAMP
)
LANGUAGE plpgsql AS $$
BEGIN
    INSERT INTO performances (venue_id, artist_id, start_time, end_time)
    VALUES (p_venue_id, p_artist_id, p_start_time, p_end_time);
    RAISE NOTICE 'Performance added successfully.';
END;
$$;

CALL add_performance(2, 1, '2027-07-11 18:00', '2027-07-11 19:30');

CREATE OR REPLACE FUNCTION get_festival_total_capacity(p_festival_id INT)
RETURNS INT
LANGUAGE plpgsql AS $$
DECLARE
    v_total INT;
BEGIN
    SELECT COALESCE(SUM(capacity), 0)
    INTO v_total
    FROM venues
    WHERE festival_id = p_festival_id;
    RETURN v_total;
END;
$$;

SELECT festival_id, name,
       get_festival_total_capacity(festival_id) AS total_capacity
FROM festivals;

CREATE OR REPLACE FUNCTION fn_check_performance_time()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.end_time <= NEW.start_time THEN
        RAISE EXCEPTION 'End time must be after start time.';
    END IF;

    IF EXISTS (
        SELECT 1 FROM performances p
        WHERE p.venue_id = NEW.venue_id
          AND p.performance_id <> COALESCE(NEW.performance_id, -1)
          AND NEW.start_time < p.end_time
          AND NEW.end_time   > p.start_time
    ) THEN
        RAISE EXCEPTION 'This venue already has a performance at that time.';
    END IF;

    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_check_performance_time
BEFORE INSERT OR UPDATE ON performances
FOR EACH ROW
EXECUTE FUNCTION fn_check_performance_time();

CREATE OR REPLACE PROCEDURE update_equipment_status(
    p_equipment_id INT,
    p_new_status   VARCHAR
)
LANGUAGE plpgsql AS $$
DECLARE
    v_count INT;
BEGIN
    SELECT COUNT(*) INTO v_count
    FROM equipment
    WHERE equipment_id = p_equipment_id;

    IF v_count = 0 THEN
        RAISE EXCEPTION 'Equipment ID % not found.', p_equipment_id;
    END IF;

    UPDATE equipment
    SET status = p_new_status
    WHERE equipment_id = p_equipment_id;

    RAISE NOTICE 'Status updated to: %', p_new_status;
END;
$$;

CALL update_equipment_status(1, 'active');

CREATE OR REPLACE FUNCTION count_performances_for_artist(p_artist_id INT)
RETURNS INT
LANGUAGE plpgsql AS $$
DECLARE
    v_count INT;
BEGIN
    SELECT COUNT(*) INTO v_count
    FROM performances
    WHERE artist_id = p_artist_id;
    RETURN v_count;
END;
$$;

SELECT artist_id, name,
       count_performances_for_artist(artist_id) AS total_performances
FROM artists
ORDER BY total_performances DESC;

CREATE OR REPLACE FUNCTION fn_check_ticket_availability()
RETURNS TRIGGER
LANGUAGE plpgsql AS $$
DECLARE
    v_total INT;
    v_sold  INT;
BEGIN
    SELECT quantity INTO v_total
    FROM ticket_types
    WHERE ticket_type_id = NEW.ticket_type_id;

    SELECT COALESCE(SUM(quantity), 0) INTO v_sold
    FROM ticket_sales
    WHERE ticket_type_id = NEW.ticket_type_id
      AND sale_id <> COALESCE(NEW.sale_id, -1);

    IF v_sold + NEW.quantity > v_total THEN
        RAISE EXCEPTION 'Not enough tickets left. Available: %', v_total - v_sold;
    END IF;

    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_check_ticket_availability
BEFORE INSERT OR UPDATE ON ticket_sales
FOR EACH ROW
EXECUTE FUNCTION fn_check_ticket_availability();

SELECT f.name AS festival_name, v.name AS venue_name,
       a.name AS artist_name, a.genre,
       p.start_time, p.end_time
FROM festivals f
JOIN venues v        ON v.festival_id = f.festival_id
JOIN performances p  ON p.venue_id    = v.venue_id
JOIN artists a       ON a.artist_id   = p.artist_id
ORDER BY f.name, p.start_time;

SELECT f.name AS festival_name,
       SUM(ts.quantity)                         AS tickets_sold,
       SUM(ts.quantity * tt.price)              AS total_revenue,
       ROUND(AVG(tt.price)::NUMERIC, 2)         AS avg_ticket_price
FROM festivals f
JOIN ticket_types tt ON tt.festival_id    = f.festival_id
JOIN ticket_sales ts ON ts.ticket_type_id = tt.ticket_type_id
GROUP BY f.name
ORDER BY total_revenue DESC;

SELECT f.festival_id, f.name, f.location,
       COUNT(DISTINCT v.venue_id)        AS num_venues,
       COUNT(DISTINCT p.performance_id)  AS num_performances,
       COUNT(DISTINCT e.equipment_id)    AS num_equipment
FROM festivals f
LEFT JOIN venues v       ON v.festival_id = f.festival_id
LEFT JOIN performances p ON p.venue_id    = v.venue_id
LEFT JOIN equipment e    ON e.festival_id = f.festival_id
GROUP BY f.festival_id, f.name, f.location
ORDER BY num_venues DESC;

SELECT u.user_id, u.name, u.email,
       ug.name AS group_name,
       COALESCE(SUM(ts.quantity), 0) AS tickets_bought
FROM users u
JOIN user_groups ug      ON ug.group_id = u.group_id
LEFT JOIN ticket_sales ts ON ts.user_id = u.user_id
GROUP BY u.user_id, u.name, u.email, ug.name
ORDER BY ug.name, u.name;

SELECT v.venue_id, v.name AS venue_name, v.capacity, f.name AS festival_name
FROM venues v
JOIN festivals f ON f.festival_id = v.festival_id
WHERE v.venue_id NOT IN (
    SELECT DISTINCT venue_id FROM performances
)
ORDER BY v.venue_id;

SELECT DISTINCT ON (f.festival_id)
       f.name AS festival_name, a.name AS artist_name,
       v.name AS venue_name, p.end_time
FROM performances p
JOIN venues v    ON v.venue_id    = p.venue_id
JOIN festivals f ON f.festival_id = v.festival_id
JOIN artists a   ON a.artist_id   = p.artist_id
ORDER BY f.festival_id, p.end_time DESC;

SELECT f.name AS festival_name, tt.name AS ticket_type, tt.quantity AS total_tickets,
       COALESCE(s.sold, 0)                      AS sold,
       tt.quantity - COALESCE(s.sold, 0)        AS remaining,
       ROUND(COALESCE(s.sold, 0) * 100.0 / tt.quantity, 1) AS percent_sold
FROM ticket_types tt
JOIN festivals f ON f.festival_id = tt.festival_id
LEFT JOIN (
    SELECT ticket_type_id, SUM(quantity) AS sold
    FROM ticket_sales
    GROUP BY ticket_type_id
) s ON s.ticket_type_id = tt.ticket_type_id
ORDER BY f.name, tt.name;