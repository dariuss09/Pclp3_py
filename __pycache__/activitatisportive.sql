CREATE TABLE IF NOT EXISTS TipActivitate(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nume VARCHAR(40),
    coeficient_intensitate INT
);

CREATE TABLE IF NOT EXISTS SesiuneSport(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    activitate_id INT,
    durata_minute INT,
    data_sesiunii DATE,
    FOREIGN KEY (activitate_id) REFERENCES TipActivitate(id)
);

DELETE FROM TipActivitate;
INSERT INTO TipActivitate (nume, coeficient_intensitate) VALUES
('Alergare usoara', 6), ('Alergare sprint', 9), ('Drumetie montana', 7),
('Ciclism sosea', 6), ('MTB (Mountain Bike)', 8), ('Inot', 8),
('Fotbal', 8), ('Baschet', 8), ('Tenis de camp', 7),
('Tenis de masa', 5), ('Volei', 6), ('Handbal', 8),
('Antrenament forta (Sala)', 8), ('Crossfit', 10), ('Yoga', 3),
('Pilates', 4), ('Stretching', 2), ('Mers pe jos', 2),
('Alpinism / Escalada', 9), ('Bouldering', 8), ('Schi alpin', 7),
('Schi de tura', 9), ('Snowboard', 7), ('Patinaj pe gheata', 6),
('Role', 5), ('Caiac / Canoe', 7), ('Canotaj', 8),
('Arte martiale', 8), ('Box', 9), ('Dans / Aerobic', 6);

DELETE FROM SesiuneSport;
INSERT INTO SesiuneSport (activitate_id, durata_minute, data_sesiunii) VALUES
(1, 45, '2026-10-01'), (13, 60, '2026-10-02'), (3, 240, '2026-10-04'),
(15, 30, '2026-10-05'), (1, 50, '2026-10-07'), (6, 45, '2026-10-08'),
(13, 75, '2026-10-10'), (4, 120, '2026-10-11'), (1, 40, '2026-10-13'),
(17, 20, '2026-10-14'), (7, 90, '2026-10-15'), (13, 55, '2026-10-17'),
(3, 300, '2026-10-18'), (18, 60, '2026-10-19'), (6, 50, '2026-10-21'),
(1, 45, '2026-10-22'), (14, 40, '2026-10-24'), (5, 150, '2026-10-25'),
(15, 45, '2026-10-26'), (1, 50, '2026-10-28'), (9, 60, '2026-10-29'),
(13, 70, '2026-10-31'), (4, 90, '2026-11-01'), (1, 45, '2026-11-03'),
(6, 45, '2026-11-04'), (14, 50, '2026-11-06'), (3, 360, '2026-11-07'),
(18, 40, '2026-11-08'), (13, 60, '2026-11-10'), (1, 40, '2026-11-11'),
(7, 90, '2026-11-13'), (21, 120, '2026-11-14'), (15, 30, '2026-11-15');