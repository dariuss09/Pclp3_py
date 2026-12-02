import os
from datetime import datetime

import joblib
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from database import BazaDate
from sklearn.ensemble import RandomForestClassifier


class AnalizatorSport:
    def __init__(self, db: BazaDate, folder_grafice: str = "grafice"):
        self.db = db
        self.folder_grafice = folder_grafice
        os.makedirs(self.folder_grafice, exist_ok=True)

    def genereaza_grafic_clasament(self) -> str:
        """Generează un grafic Seaborn cu totalul minutelor per utilizator."""
        date = self.db.obtine_clasament()
        df = pd.DataFrame(date)

        plt.figure(figsize=(7, 4))
        sns.barplot(data=df, x="nume", y="total_minute", palette="viridis")
        plt.title("Clasament utilizatori - Total minute antrenament")
        plt.xlabel("Utilizator")
        plt.ylabel("Minute totale")
        plt.tight_layout()

        cale = os.path.join(self.folder_grafice, "clasament.png")
        plt.savefig(cale)
        plt.close()
        return cale

    def genereaza_grafic_progres_user(self, user_id: int):
        df = self.db.obtine_dataframe_complet()
        df_user = df[
            df["user_id"] == user_id
        ].copy()  #!!!obligatoriu facem copie pentru a evita eroarea de mai jos, cand adaugam sesiuni noi

        if df_user.empty:
            raise ValueError("Utilizatorul nu are încă sesiuni înregistrate.")

        df_user["data_sesiunii"] = pd.to_datetime(
            df_user["data_sesiunii"]
        )  # converteste string-ul in format data calendaristica
        df_user["saptamana"] = (
            df_user["data_sesiunii"].dt.isocalendar().week
        )  # isocalendar converteste data calendaristica in format de zile,saptamani,luni, dar noi pastra doar saptamanile

        progres = df_user.groupby("saptamana")["durata_minute"].sum().reset_index()
        obiectiv = df_user["obiectiv_saptamanal"].iloc[0]
        nume_user = df_user["utilizator"].iloc[0]

        plt.figure(figsize=(7, 4))
        sns.barplot(data=progres, x="saptamana", y="durata_minute", color="#4c72b0")
        plt.axhline(
            obiectiv, color="red", linestyle="--", label=f"Obiectiv ({obiectiv} min)"
        )
        plt.title(f"Progres săptămânal - {nume_user}")
        plt.xlabel("Numărul săptămânii")
        plt.ylabel("Minute")
        plt.legend()
        plt.tight_layout()

        cale = os.path.join(self.folder_grafice, f"progres_user_{user_id}.png")
        plt.savefig(cale)
        plt.close()
        return cale


class PredictorObiectiv:
    def __init__(self, db: BazaDate, cale_model: str = "model_obiectiv_rf.pkl"):
        self.db = db
        self.cale_model = cale_model
        self.model = None

    def _pregateste_date_saptamanale(self) -> pd.DataFrame:
        df = self.db.obtine_dataframe_complet()
        df["data_sesiunii"] = pd.to_datetime(df["data_sesiunii"])
        df["saptamana"] = df["data_sesiunii"].dt.isocalendar().week
        df["zi_saptamana"] = df["data_sesiunii"].dt.dayofweek  # 0=Luni ... 6=Duminică

        randuri = []
        for cheie, grup in df.groupby(["user_id", "saptamana"]):
            uid = cheie[0]
            sapt = cheie[1]
            obiectiv = int(grup["obiectiv_saptamanal"].iloc[0])
            total_sapt = int(grup["durata_minute"].sum())

            # Pentru fiecare zi de la Luni (0) la Sâmbătă (5)
            for zi in range(6):
                pana_azi = grup[grup["zi_saptamana"] <= zi]

                randuri.append(
                    {
                        "user_id": uid,
                        "saptamana": int(sapt),
                        "zi_curenta": zi,
                        "minute_acumulate": int(pana_azi["durata_minute"].sum()),
                        "sesiuni_acumulate": len(pana_azi),
                        "obiectiv_saptamanal": obiectiv,
                        "total_sapt": total_sapt,
                        "atins_obiectiv": 1 if total_sapt >= obiectiv else 0,
                    }
                )

        return pd.DataFrame(randuri)

    def antreneaza(self):
        df_sapt = self._pregateste_date_saptamanale()

        X = df_sapt[
            [
                "zi_curenta",
                "minute_acumulate",
                "sesiuni_acumulate",
                "obiectiv_saptamanal",
            ]
        ]
        y = df_sapt["atins_obiectiv"]

        self.model = RandomForestClassifier(
            n_estimators=50, max_depth=3, random_state=42
        )
        self.model.fit(X, y)
        joblib.dump(self.model, self.cale_model)

    def _incarca_model(self):
        if self.model is None:
            if os.path.exists(self.cale_model):
                self.model = joblib.load(self.cale_model)
            else:
                self.antreneaza()

    def antreneaza(self):
        """Antrenează Random Forest pe fotografiile zilnice și salvează modelul."""
        df_sapt = self._pregateste_date_saptamanale()

        X = df_sapt[
            [
                "zi_curenta",
                "minute_acumulate",
                "sesiuni_acumulate",
                "obiectiv_saptamanal",
            ]
        ]
        y = df_sapt["atins_obiectiv"]

        self.model = RandomForestClassifier(
            n_estimators=50, max_depth=3, random_state=42
        )
        self.model.fit(X, y)
        joblib.dump(self.model, self.cale_model)

    def prezice_si_recomanda(self, user_id: int, zi_curenta: int = None) -> dict:
        """Prezice probabilitatea de atingere a obiectivului în ziua curentă și generează un reminder."""
        self._incarca_model()
        df_sapt = self._pregateste_date_saptamanale()
        df_user = df_sapt[df_sapt["user_id"] == user_id]

        if df_user.empty:
            return {
                "probabilitate_atingere": 0.0,
                "minute_ramase": 0,
                "reminder": "Nu ai încă sesiuni înregistrate. Începe azi cu 30 min de Mers pe jos sau Alergare ușoară!",
            }

        # Dacă nu specificăm manual o zi, luăm ziua reală de azi (0=Luni ... max 5=Sâmbătă)
        if zi_curenta is None:
            zi_curenta = min(datetime.now().weekday(), 5)

        ultima_sapt = df_user["saptamana"].max()
        ultima = df_user[
            (df_user["saptamana"] == ultima_sapt)
            & (df_user["zi_curenta"] == zi_curenta)
        ].iloc[0]

        X_nou = pd.DataFrame(
            [
                {
                    "zi_curenta": ultima["zi_curenta"],
                    "minute_acumulate": ultima["minute_acumulate"],
                    "sesiuni_acumulate": ultima["sesiuni_acumulate"],
                    "obiectiv_saptamanal": ultima["obiectiv_saptamanal"],
                }
            ]
        )

        # Probabilitatea clasei 1 (atingere obiectiv)
        prob_succes = float(self.model.predict_proba(X_nou)[0][1]) * 100
        minute_ramase = max(
            0, int(ultima["obiectiv_saptamanal"] - ultima["minute_acumulate"])
        )

        # Generăm reminder-ul concret
        if minute_ramase == 0:
            reminder = "Felicitări! Ți-ai atins deja obiectivul săptămânal. Poți face 20 min de Stretching pentru recuperare."
        elif prob_succes < 50:
            durata_sugerata = min(45, minute_ramase)
            reminder = (
                f"Atenție! Ai doar {prob_succes:.0f}% șanse să atingi obiectivul. "
                f"Îți recomandăm azi {durata_sugerata} min de Alergare ușoară sau Ciclism (mai ai nevoie de {minute_ramase} min în total)."
            )
        else:
            reminder = (
                f"Ești pe drumul cel bun ({prob_succes:.0f}% șanse de succes). "
                f"Mai ai nevoie de {minute_ramase} min până la finalul săptămânii — încearcă o sesiune de 30 min de Înot sau Sală."
            )

        return {
            "saptamana_analizata": int(ultima["saptamana"]),
            "zi_curenta": int(zi_curenta),
            "minute_actuale": int(ultima["minute_acumulate"]),
            "obiectiv_saptamanal": int(ultima["obiectiv_saptamanal"]),
            "minute_ramase": minute_ramase,
            "probabilitate_atingere": round(prob_succes, 1),
            "reminder": reminder,
        }


# --- TEST RAPID (rulează direct: python ml_analiza.py) ---
if __name__ == "__main__":
    db = BazaDate()

    analizator = AnalizatorSport(db)
    print("Grafic clasament salvat în:", analizator.genereaza_grafic_clasament())
    print(
        "Grafic progres Ionuț salvat în:",
        analizator.genereaza_grafic_progres_user(user_id=1),
    )

    predictor = PredictorObiectiv(db)
    predictor.antreneaza()
    print("\nPredicție și reminder pentru Ionuț (user_id=1):")
    print(predictor.prezice_si_recomanda(user_id=1))
