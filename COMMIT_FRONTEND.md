# Commit Frontend – Jurnal de Activitate Fizică (P08)
**Autor:** Cristinescu Darius-Petre (Responsabil Frontend)

## 1. Ce am făcut, pe scurt

Pagina web veche era scrisă pentru **Flask/Jinja** (`{% %}`, `{{ }}`), dar backend-ul proiectului este **FastAPI**, care nu trimite pagini HTML, ci doar date în format **JSON**. Din cauza asta pagina nu putea funcționa. Am rescris frontend-ul ca să vorbească direct cu API-ul FastAPI, folosind **JavaScript (`fetch`)**.

**Backend-ul, baza de date și SQL-ul NU au fost modificate** (`main.py`, `database.py`, `ml_analiza.py`, `init.sql` sunt neatinse).

## 2. Fișierele modificate

| Fișier | Ce s-a făcut |
|---|---|
| `templates/index.html` | **Rescris.** Fără Jinja. Conține zone goale cu `id`, pe care JavaScript-ul le umple cu date. |
| `static/app.js` | **Fișier nou.** Toată logica: cereri la server, afișare date, formulare, mesaje de eroare. |
| `static/style.css` | **Completat.** Am șters blocurile duplicate de la final și am adăugat stiluri pentru secțiunile noi. |

## 3. Ce poate face pagina acum

1. **Alegi un utilizator** dintr-o listă (date de la `GET /utilizatori`).
2. **Creezi un utilizator nou** cu nume și obiectiv (`POST /utilizatori`).
3. **Vezi totalul de minute dintr-o săptămână** și o bară de progres față de obiectiv (`GET /total/{id}`) – **Cerința 2**.
4. **Adaugi o sesiune** cu sport, durată și dată (`POST /sesiuni`).
   Dacă durata e `-10` sau `0`, serverul răspunde **400** și pagina arată o **alertă roșie** cu mesajul lui; nu se salvează nimic – **Cerința 1**.
5. **Vezi istoricul sesiunilor** (`GET /sesiuni/{id}`).
6. **Vezi predicția și reminderul** Random Forest (`GET /predictie/{id}`) – **Cerința 4**.
7. **Vezi clasamentul** (`GET /clasament`).
8. **Vezi graficele** Seaborn generate de server (`/grafic/progres/{id}` și `/grafic/clasament`).

## 4. Extra (lucruri adăugate peste ce era în macheta veche)

- **Selecție / creare de profil** (nu exista).
- **Listă de sporturi încărcată de la server** (înainte erau 6 opțiuni scrise de mână; serverul cere `id`-ul sportului, nu textul).
- **Selector de săptămână**: datele demo se opresc pe 29 noiembrie 2026, deci „săptămâna de azi” ar da 0. Pagina alege automat săptămâna ultimei sesiuni a utilizatorului, iar tu o poți schimba.
- **Clasament, predicție, reminder și grafice** (lipseau complet).
- **Mesaje de succes (verde) și de eroare (roșu)** luate direct din răspunsul serverului.
- **Mesaj clar dacă serverul e oprit** („L-ai pornit?”).
- **Protecție simplă**: numele utilizatorilor sunt „curățate” (`curata()`) înainte de a fi puse în pagină, ca un nume cu `<` să nu strice pagina.
- **CSS**: am eliminat codul duplicat (media query și animația `fadeIn` apăreau de două ori).

## 5. Cum se rulează

```bash
# 1. Pornești serverul (în WSL), din folderul proiectului
cd ~/proiect_py/Pclp3_py
source venv/bin/activate
uvicorn main:app --reload
```

2. Deschizi `templates/index.html` în browser (dublu-click, sau în VS Code → *Open with Live Server*).
3. Dacă baza de date e goală, rulezi o singură dată `python database.py` (**atenție:** șterge tot și reface datele demo).

Pagina nu e servită de FastAPI (n-am modificat `main.py`), de aceea `app.js` conține adresa serverului: `const API = "http://127.0.0.1:8000";`. Cererile merg pentru că `main.py` are **CORS** activat (`allow_origins=["*"]`).

## 6. Cum funcționează, explicat simplu

### 6.1 Cele trei fișiere

- **`index.html`** = scheletul (ca piesele de Lego).
- **`style.css`** = hainele (culori, mărimi).
- **`app.js`** = creierul (cere date și le pune în piese).

### 6.2 Ideea principală

HTML-ul are piese **goale** cu un nume (`id`):
```html
<tbody id="tabel-sesiuni"></tbody>
```
JavaScript-ul le găsește după nume și le umple:
```js
el("tabel-sesiuni").innerHTML = "<tr>...</tr>";
```
Datele vin de la server.

### 6.3 Drumul unei cereri (`cerere()` din `app.js`)

```mermaid
sequenceDiagram
    participant P as Pagina (app.js)
    participant S as Server FastAPI
    P->>S: fetch("/clasament")
    S-->>P: JSON [{nume:"Ionut", total_minute:...}, ...]
    P->>P: construiește rânduri de tabel
    P->>P: le pune în pagină (innerHTML)
```

`cerere()` este „ospătarul”:
1. `fetch(...)` trimite cererea.
2. `await` așteaptă răspunsul fără să blocheze pagina.
3. `.json()` transformă textul primit în obiect JavaScript.
4. Dacă `raspuns.ok` este `false` (cod 400, 404, 422), aruncă o eroare cu mesajul serverului.

### 6.4 Cerința 1: eroarea pentru durată negativă, pas cu pas

1. Scrii `-10` și apeși butonul → apare evenimentul `submit`.
2. `e.preventDefault()` oprește reîncărcarea paginii.
3. Citim câmpurile și trimitem un `POST /sesiuni` cu JSON.
4. Serverul (`database.py`) vede `durata <= 0` → `ValueError` → răspuns **400** cu `{"detail": "..."}`.
5. `cerere()` vede `ok == false` → aruncă eroare.
6. `catch` o prinde → `afiseazaMesaj(eroare.message, "error")` → apare alerta roșie.
7. Nimic nu s-a salvat în baza de date.

> În HTML nu am pus `min="1"` pe câmpul de durată, intenționat: vrem ca valoarea negativă să ajungă la server, ca să demonstrăm validarea de acolo. Validarea „adevărată” e pe server, pentru că cea din browser poate fi ocolită.

### 6.5 Funcțiile din `app.js`

| Funcție | Ce face |
|---|---|
| `el(id)` | Scurtătură pentru `document.getElementById`. |
| `curata(text)` | Înlocuiește `<`, `>`, `&`, ca textul să nu fie luat drept HTML. |
| `cerere(url, optiuni)` | Trimite cererea la server, întoarce JSON-ul sau aruncă eroare. |
| `afiseazaMesaj(text, tip)` | Alertă verde (`success`) sau roșie (`error`). |
| `formatData(d)` | Dată JS → text `AAAA-LL-ZZ`. |
| `saptamana(dataText)` | Dintr-o zi, calculează Luni și Duminica din acea săptămână. |
| `userCurent()` | Id-ul utilizatorului ales în listă. |
| `incarcaUtilizatori()` | Umple lista cu utilizatori. |
| `incarcaActivitati()` | Umple lista cu cele 15 sporturi. |
| `incarcaDashboard()` | Istoric, total săptămânal, bară de progres, predicție, grafic de progres. |
| `incarcaClasament()` | Tabelul de clasament și graficul lui. |
| `init()` | Rulează o dată la deschiderea paginii și apelează funcțiile de mai sus. |

### 6.6 Evenimente

| Eveniment | Ce se întâmplă |
|---|---|
| `submit` pe formularul de sesiune | Trimite sesiunea la server. |
| `submit` pe formularul de utilizator | Creează utilizatorul și îl selectează. |
| `change` pe lista de utilizatori | Reîncarcă dashboard-ul pentru omul ales. |
| `change` pe data săptămânii | Reîncarcă totalul pentru acea săptămână. |

### 6.7 Concepte pe scurt

- **DOM** = pagina văzută de JavaScript ca o structură de piese pe care le poate schimba.
- **`fetch` + `async/await`** = cerere către server, fără să înghețe pagina.
- **JSON** = formatul în care Python și JavaScript își trimit datele.
- **`addEventListener`** = „când se întâmplă X, rulează funcția Y”.
- **`.map(...).join("")`** = transformă fiecare element dintr-o listă în HTML și le lipește.
- **`?t=Date.now()`** la imagini = forțează browserul să ia poza nouă, nu pe cea veche.
- **CORS** = permisiunea dată de server ca o pagină de pe altă adresă să-i facă cereri.

## 7. Testare (probe de acceptare)

| Test | Pași | Rezultat așteptat |
|---|---|---|
| **Cerința 1** | Alegi un sport, durata `-10`, apeși „Înregistrează Sesiunea” | Alertă roșie; în DevTools (F12 → Network) cererea are status **400**; nimic nou în tabel. |
| **Cerința 2** | Alegi Ionut, săptămâna 23–29 noiembrie 2026 | Volum săptămânal = **50 minute**. |
| **Cerința 3** | Adaugi o sesiune validă, oprești și repornești `uvicorn`, reîncarci pagina | Sesiunea există în istoric. |
| **Cerința 4** | Alegi Ionut | Apare procentul și un reminder. |
| **Utilizator nou** | Creezi un profil | Apare în listă și se selectează singur. |

## 8. Limitări cunoscute (din motive de backend, nemodificat)

- Dacă serverul e oprit, pagina arată mesajul „Nu mă pot conecta la server”.
- Graficul de progres și predicția pentru un utilizator fără sesiuni: graficul se ascunde, iar predicția arată 0%.
- Pagina se deschide separat de server. Dacă vrea echipa să o servească FastAPI direct, trebuie adăugate două rute în `main.py` (decizia e a colegei care se ocupă de el).
- `index.html` din rădăcina proiectului este doar o machetă veche, cu date false; nu face parte din aplicație.

## 9. Mesaj de commit sugerat

```
Frontend: pagină funcțională conectată la API-ul FastAPI

- templates/index.html rescris fără Jinja (zone cu id completate din JS)
- static/app.js nou: fetch către API, formulare, alerte de eroare/succes
- selecție și creare utilizatori, clasament, predicție + reminder, grafice
- selector de săptămână pentru totalul săptămânal
- static/style.css: eliminate duplicatele, adăugate stiluri noi
- backend, baza de date și SQL nemodificate
```
