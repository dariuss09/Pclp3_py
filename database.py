import sqlite3

import pandas as pd


class BazaDate:
    def __init__(self, cale_db: str = "jurnal_sportiv.db"):
        self.cale_db = cale_db

    def _conecteaza(self):
        conn = sqlite3.connect(self.cale_db)
        conn.row_factory = sqlite3.Row  # Permite accesarea coloanelor după nume
        return conn

    def initializeaza_din_sql(self, cale_sql: str = "init.sql"):
        conn = self._conecteaza()
        fisier = open(cale_sql, "r", encoding="utf-8")
        script_sql = fisier.read()
        fisier.close()
        conn.executescript(script_sql)
        conn.commit()
        conn.close()

    def adauga_utilizator(self, nume: str, obiectiv_saptamanal: int):
        if not nume or not nume.strip():
            raise ValueError("Numele utilizatorului nu poate fi gol!")
        if obiectiv_saptamanal <= 0:
            raise ValueError("Obiectivul săptămânal trebuie să fie pozitiv!")

        with self._conecteaza() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO Utilizatori (nume, obiectiv_saptamanal) VALUES (?, ?)",
                (nume.strip(), obiectiv_saptamanal),
            )
            conn.commit()
            return (
                cursor.lastrowid
            )  # lastrowid creste automat id-ul generat, pe care il si returneaza

    def obtine_utilizatori(self):
        with self._conecteaza() as conn:
            randuri = conn.execute("SELECT * FROM Utilizatori ORDER BY nume").fetchall()
            return [dict(r) for r in randuri]

    def obtine_activitati(self):
        with self._conecteaza() as conn:
            randuri = conn.execute(
                "SELECT * FROM TipActivitate ORDER BY nume"
            ).fetchall()
            return [dict(r) for r in randuri]

    def adauga_sesiune(
        self, user_id: int, activitate_id: int, durata_minute: int, data_sesiunii: str
    ):
        if durata_minute <= 0:
            raise ValueError("Durata trebuie să fie un număr pozitiv (> 0)!")

        with self._conecteaza() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO SesiuneSport (user_id, activitate_id, durata_minute, data_sesiunii)
                VALUES (?, ?, ?, ?)
                """,
                (user_id, activitate_id, durata_minute, data_sesiunii),
            )
            conn.commit()
            return cursor.lastrowid

    def obtine_sesiuni_user(self, user_id: int):
        interogare = """
            SELECT S.id, T.nume AS sport, T.coeficient_intensitate, S.durata_minute, S.data_sesiunii
            FROM SesiuneSport S
            INNER JOIN TipActivitate T ON S.activitate_id = T.id
            WHERE S.user_id = ?
            ORDER BY S.data_sesiunii DESC
        """
        with self._conecteaza() as conn:
            randuri = conn.execute(interogare, (user_id,)).fetchall()
            return [dict(r) for r in randuri]

    def calculeaza_total_perioada(
        self, user_id: int, data_start: str, data_final: str
    ) -> int:
        """Calculează suma minutelor pentru un user într-un interval (ex: o săptămână)."""
        interogare = """
            SELECT COALESCE(SUM(durata_minute), 0) AS total
            FROM SesiuneSport
            WHERE user_id = ? AND data_sesiunii BETWEEN ? AND ?
        """
        with self._conecteaza() as conn:
            rezultat = conn.execute(
                interogare, (user_id, data_start, data_final)
            ).fetchone()
            return int(
                rezultat["total"]
            )  # am folosit coalesce pentru a transforma o valoare de 'none' in 0, astfel incat in dictionar sa avem un int

    def obtine_clasament(self):
        interogare = """
            SELECT U.id, U.nume, U.obiectiv_saptamanal,
                   COUNT(S.id) AS numar_sesiuni,
                   COALESCE(SUM(S.durata_minute), 0) AS total_minute
            FROM Utilizatori U
            LEFT JOIN SesiuneSport S ON U.id = S.user_id
            GROUP BY U.id
            ORDER BY total_minute DESC
        """
        with self._conecteaza() as conn:
            randuri = conn.execute(interogare).fetchall()
            return [dict(r) for r in randuri]

    def obtine_dataframe_complet(self) -> pd.DataFrame:
        interogare = """
            SELECT U.id AS user_id, U.nume AS utilizator, U.obiectiv_saptamanal,
                   T.nume AS sport, T.coeficient_intensitate,
                   S.durata_minute, S.data_sesiunii
            FROM SesiuneSport S
            INNER JOIN Utilizatori U ON S.user_id = U.id
            INNER JOIN TipActivitate T ON S.activitate_id = T.id
        """
        with self._conecteaza() as conn:
            return pd.read_sql_query(interogare, conn)


if __name__ == "__main__":
    db = BazaDate()
    db.initializeaza_din_sql("init.sql")
    print("Baza de date a fost creată și populată cu succes!\n")

    # Test proba de acceptare P08 (Ionuț: 20 + 30 = 50 min în săptămâna 23-29 Nov)
    total_ionut = db.calculeaza_total_perioada(
        user_id=1, data_start="2026-11-23", data_final="2026-11-29"
    )
    print(f"Total Ionuț (23-29 Nov): {total_ionut} minute (așteptat: 50)")

    # Test clasament
    for rand in db.obtine_clasament():
        print(
            f" - {rand['nume']}: {rand['total_minute']} min ({rand['numar_sesiuni']} sesiuni)"
        )

    # Test validare durată negativă
    try:
        db.adauga_sesiune(
            user_id=1, activitate_id=1, durata_minute=-10, data_sesiunii="2026-11-30"
        )
    except ValueError as e:
        print(f"\nValidare OK (eroare prinsă corect): {e}")
