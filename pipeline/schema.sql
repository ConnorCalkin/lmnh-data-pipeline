-- This file should contain all code required to create & seed database tables.

CREATE TABLE IF NOT EXISTS floor (
    floor_id SERIAL PRIMARY KEY,
    floor_name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS department (
    department_id SERIAL PRIMARY KEY,
    department_name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS rating (
    rating_id INT PRIMARY KEY,
    rating_name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS event (
    event_id INT PRIMARY KEY,
    event_name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS exhibition (
    exhibition_id SERIAL PRIMARY KEY,
    exhibition_name TEXT NOT NULL,
    department_id INT REFERENCES department(department_id),
    floor_id INT REFERENCES floor(floor_id),
    start_date TIMESTAMP,
    description TEXT
);

CREATE TABLE IF NOT EXISTS kiosk_output (
    output_id SERIAL PRIMARY KEY,
    --check if timestamp is after 9am and before 6pm
    at TIMESTAMP DEFAULT CURRENT_TIMESTAMP CHECK (EXTRACT(HOUR FROM "at") >= 9 AND EXTRACT(HOUR FROM "at") <= 18),
    exhibition_id INT REFERENCES exhibition(exhibition_id),
    rating_id INT REFERENCES rating(rating_id),
    event_id INT REFERENCES event(event_id)
);


INSERT INTO rating (rating_id, rating_name) VALUES
  (0, 'Terrible'),
  (1, 'Bad'),
  (2, 'Neutral'),
  (3, 'Good'),
  (4, 'Amazing');

INSERT INTO event (event_id, event_name) VALUES
  (0, 'assistance'),
  (1, 'emergency');
