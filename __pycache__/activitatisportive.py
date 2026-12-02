import sqlite3

conexiune = sqlite3.connect("activitatisportive.db")
cursor = conexiune.cursor()
with open("activitatisportive.sql", "r", encoding="utf-8") as fisier:
    script_sql = fisier.read()
cursor.executescript(script_sql)
conexiune.commit()
conexiune.close()
