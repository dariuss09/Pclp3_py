CREATE TABLE IF NOT EXISTS Utilizatori (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nume TEXT NOT NULL UNIQUE,
    obiectiv_saptamanal INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS TipActivitate (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nume TEXT NOT NULL UNIQUE,
    coeficient_intensitate INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS SesiuneSport (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    activitate_id INTEGER NOT NULL,
    durata_minute INTEGER NOT NULL,
    data_sesiunii DATE NOT NULL,
    FOREIGN KEY (user_id) REFERENCES Utilizatori(id),
    FOREIGN KEY (activitate_id) REFERENCES TipActivitate(id)
);

DELETE FROM SesiuneSport;
DELETE FROM Utilizatori;
DELETE FROM TipActivitate;

--Reset contoarele de autoincrement
DELETE FROM sqlite_sequence WHERE name IN ('Utilizatori', 'TipActivitate', 'SesiuneSport');

-- 2. Popularea utilizatorilor (4 profiluri)
INSERT INTO Utilizatori (nume, obiectiv_saptamanal) VALUES
('Ionut', 180),
('Darius', 150),
('Bianca', 120),
('Ana', 100);

-- 3. Popularea tipurilor de activități (15 sporturi)
INSERT INTO TipActivitate (nume, coeficient_intensitate) VALUES
('Alergare usoara', 6),
('Alergare sprint', 9),
('Drumetie montana', 7),
('Ciclism sosea', 6),
('MTB', 8),
('Inot', 8),
('Fotbal', 8),
('Tenis de camp', 7),
('Antrenament forta (Sala)', 8),
('Crossfit', 10),
('Yoga', 3),
('Pilates', 4),
('Stretching', 2),
('Mers pe jos', 2),
('Escalada', 9);

-- 4. Popularea istoricului pe 4 săptămâni (40 de sesiuni)
-- Săptămâna 1: 2 - 8 Noiembrie 2026
INSERT INTO SesiuneSport (user_id, activitate_id, durata_minute, data_sesiunii) VALUES
(1, 1, 45, '2026-11-02'), (1, 9, 60, '2026-11-04'), (1, 3, 120, '2026-11-07'),
(2, 7, 90, '2026-11-03'), (2, 9, 60, '2026-11-06'),
(3, 11, 40, '2026-11-02'), (3, 1, 30, '2026-11-05'), (3, 12, 45, '2026-11-08'),
(4, 14, 50, '2026-11-03'), (4, 11, 30, '2026-11-06'),

-- Săptămâna 2: 9 - 15 Noiembrie 2026
(1, 1, 50, '2026-11-09'), (1, 6, 45, '2026-11-11'), (1, 10, 40, '2026-11-13'), (1, 13, 25, '2026-11-15'),
(2, 9, 70, '2026-11-10'), (2, 4, 60, '2026-11-12'),
(3, 6, 45, '2026-11-09'), (3, 12, 50, '2026-11-12'), (3, 1, 35, '2026-11-14'),
(4, 14, 40, '2026-11-10'), (4, 13, 20, '2026-11-13'),

-- Săptămâna 3: 16 - 22 Noiembrie 2026
(1, 9, 60, '2026-11-16'), (1, 1, 45, '2026-11-18'), (1, 3, 180, '2026-11-21'),
(2, 7, 90, '2026-11-17'), (2, 2, 30, '2026-11-19'), (2, 9, 50, '2026-11-22'),
(3, 11, 45, '2026-11-16'), (3, 14, 40, '2026-11-19'),
(4, 12, 45, '2026-11-17'), (4, 11, 40, '2026-11-20'), (4, 14, 30, '2026-11-22'),

-- Săptămâna 4 (recentă): 23 - 29 Noiembrie 2026
-- PROBA DE ACCEPTARE P08 pentru Ionut (user_id=1): 20 + 30 = 50 minute
(1, 1, 20, '2026-11-24'),
(1, 13, 30, '2026-11-26'),
(2, 9, 60, '2026-11-24'), (2, 8, 60, '2026-11-27'),
(3, 11, 40, '2026-11-25'), (3, 6, 45, '2026-11-28'),
(4, 14, 35, '2026-11-25'), (4, 12, 40, '2026-11-29');