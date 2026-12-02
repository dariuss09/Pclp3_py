import sqlite3

import joblib
import pandas as pd
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import make_pipeline
from xgboost import XGBClassifier

conexiune = sqlite3.connect("activitatisportive.db")
interogare = """
    SELECT S.durata_minute, T.coeficient_intensitate
    FROM SesiuneSport S
    INNER JOIN TipActivitate T ON S.activitate_id = T.id
"""
df = pd.read_sql_query(interogare, conexiune)
conexiune.close()
df["Scor_Efort"] = df["durata_minute"] * df["coeficient_intensitate"]


def calculeaza_dificultate(scor):
    if scor < 300:
        return 0
    elif scor < 600:
        return 1
    else:
        return 2


df["Clasa_Dificultate"] = df["Scor_Efort"].apply(calculeaza_dificultate)

X = df[["durata_minute", "coeficient_intensitate"]]
y = df["Clasa_Dificultate"]

param_baza = {
    "xgbclassifier__max_depth": [2, 3],
    "xgbclassifier__n_estimators": [50, 100, 200],
    "xgbclassifier__learning_rate": [0.01, 0.1, 1],
}
conducta_ml = make_pipeline(XGBClassifier())
robot_cautare = GridSearchCV(estimator=conducta_ml, param_grid=param_baza, cv=2)
robot_cautare.fit(X, y)
# print(robot_cautare.predict_proba(X, y))
joblib.dump(robot_cautare, "model_jurnal_xgb.pkl")
