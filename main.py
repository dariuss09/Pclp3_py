import sqlite3

from database import BazaDate
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from ml_analiza import AnalizatorSport, PredictorObiectiv
from pydantic import BaseModel

app = FastAPI(title="Jurnal Activitate Fizică (P08)")

# Permite interfeței web (HTML/JS) să comunice cu serverul fără erori CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inițializăm cele 3 clase OOP
db = BazaDate()
analizator = AnalizatorSport(db)
predictor = PredictorObiectiv(db)


# --- Modele pentru datele primite prin POST ---
class UtilizatorNou(BaseModel):
    nume: str
    obiectiv_saptamanal: int


class SesiuneNoua(BaseModel):
    user_id: int
    activitate_id: int
    durata_minute: int
    data_sesiunii: str  # Format: YYYY-MM-DD


# --- RUTE UTILIZATORI & ACTIVITĂȚI ---
@app.get("/utilizatori")
def lista_utilizatori():
    return db.obtine_utilizatori()


@app.post("/utilizatori")
def creeaza_utilizator(date: UtilizatorNou):
    try:
        user_id = db.adauga_utilizator(date.nume, date.obiectiv_saptamanal)
        return {"mesaj": "Utilizator creat cu succes!", "id": user_id}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=400, detail="Există deja un utilizator cu acest nume."
        )


@app.get("/activitati")
def lista_activitati():
    return db.obtine_activitati()


# --- RUTE SESIUNI & PROBA DE ACCEPTARE P08 ---
@app.get("/sesiuni/{user_id}")
def istoric_sesiuni(user_id: int):
    return db.obtine_sesiuni_user(user_id)


@app.post("/sesiuni")
def adauga_sesiune(date: SesiuneNoua):
    try:
        sesiune_id = db.adauga_sesiune(
            date.user_id, date.activitate_id, date.durata_minute, date.data_sesiunii
        )
        return {"mesaj": "Sesiune salvată cu succes!", "id": sesiune_id}
    except ValueError as e:
        # Prinde durata negativă sau 0 (proba de acceptare P08)
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/total/{user_id}")
def total_perioada(user_id: int, data_start: str, data_final: str):
    total = db.calculeaza_total_perioada(user_id, data_start, data_final)
    return {
        "user_id": user_id,
        "data_start": data_start,
        "data_final": data_final,
        "total_minute": total,
    }


@app.get("/clasament")
def clasament():
    return db.obtine_clasament()


# --- RUTE ML (RANDOM FOREST) & GRAFICE (SEABORN) ---
@app.get("/predictie/{user_id}")
def predictie_si_reminder(user_id: int, zi_curenta: int | None = None):
    return predictor.prezice_si_recomanda(user_id, zi_curenta)


@app.get("/grafic/clasament")
def grafic_clasament():
    cale = analizator.genereaza_grafic_clasament()
    return FileResponse(cale, media_type="image/png")


@app.get("/grafic/progres/{user_id}")
def grafic_progres(user_id: int):
    try:
        cale = analizator.genereaza_grafic_progres_user(user_id)
        return FileResponse(cale, media_type="image/png")
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
