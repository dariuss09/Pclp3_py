/* ==========================================================
   app.js - LOGICA PAGINII (JavaScript)
   Autor: Cristinescu Darius-Petre (Responsabil Frontend)

   Ce face fișierul ăsta, pe scurt:
   1. Cere date de la server (FastAPI) cu "fetch".
   2. Pune datele primite în pagină (tabele, numere, poze).
   3. Trimite formularele (sesiune nouă / utilizator nou) la server.
   4. Dacă serverul zice "eroare", arată alerta roșie.

   ATENȚIE: serverul trebuie pornit separat:
        uvicorn main:app --reload
   ========================================================== */


/* ----------------------------------------------------------
   0. ADRESA SERVERULUI
   Pagina e deschisă separat (nu o servește FastAPI), deci
   trebuie să știm unde stă serverul. CORS din main.py permite asta.
   ---------------------------------------------------------- */
const API = "http://127.0.0.1:8000";

// Aici ținem minte utilizatorii încărcați (ca să aflăm obiectivul fiecăruia)
let utilizatori = [];


/* ----------------------------------------------------------
   1. FUNCȚII AJUTĂTOARE (mici unelte folosite peste tot)
   ---------------------------------------------------------- */

// Scurtătură: în loc de document.getElementById("x") scriem el("x")
function el(id) {
    return document.getElementById(id);
}

// Protecție: dacă un nume conține < sau >, să nu fie luat drept HTML
function curata(text) {
    return String(text)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;");
}

/*
   cerere(url, optiuni) = "ospătarul" nostru.
   - Trimite o cerere la server și așteaptă răspunsul (await).
   - Dacă serverul răspunde cu eroare (400, 404, 422...), ARUNCĂ o eroare
     cu mesajul serverului, ca să o prindem mai jos cu try/catch.
*/
async function cerere(url, optiuni) {
    const raspuns = await fetch(API + url, optiuni);

    // Citim răspunsul ca JSON (text -> obiect JavaScript)
    const date = await raspuns.json();

    // raspuns.ok este false pentru coduri ca 400, 404, 422
    if (!raspuns.ok) {
        // La eroarea 400 serverul trimite {"detail": "mesaj text"}
        // La eroarea 422 "detail" e o listă (date lipsă / format greșit)
        if (Array.isArray(date.detail)) {
            throw new Error("Completează corect toate câmpurile!");
        }
        throw new Error(date.detail);
    }
    return date;
}

// Arată o alertă sus în pagină. tip = "error" (roșu) sau "success" (verde)
function afiseazaMesaj(text, tip) {
    const icon = tip === "success" ? "✅" : "⚠️";
    const titlu = tip === "success" ? "Confirmare:" : "Eroare:";
    el("zona-mesaje").innerHTML =
        `<div class="alert alert-${tip}">
            <span class="alert-icon">${icon}</span>
            <div class="alert-content">
                <strong>${titlu}</strong>
                <p>${curata(text)}</p>
            </div>
        </div>`;
}

// Transformă o dată JavaScript în text "AAAA-LL-ZZ" (formatul cerut de server)
function formatData(d) {
    const an = d.getFullYear();
    const luna = String(d.getMonth() + 1).padStart(2, "0"); // lunile încep de la 0!
    const zi = String(d.getDate()).padStart(2, "0");
    return `${an}-${luna}-${zi}`;
}

// Primește o dată (text) și întoarce [lunea, duminica] din acea săptămână
function saptamana(dataText) {
    const d = new Date(dataText + "T00:00:00");
    // getDay(): 0=Duminică, 1=Luni ... 6=Sâmbătă. Vrem câte zile au trecut de la Luni.
    const zileDeLaLuni = (d.getDay() + 6) % 7;

    const luni = new Date(d);
    luni.setDate(d.getDate() - zileDeLaLuni);

    const duminica = new Date(luni);
    duminica.setDate(luni.getDate() + 6);

    return [formatData(luni), formatData(duminica)];
}

// Id-ul utilizatorului ales acum în listă (ca număr)
function userCurent() {
    return Number(el("select-user").value);
}


/* ----------------------------------------------------------
   2. ÎNCĂRCAREA LISTELOR (utilizatori, activități)
   ---------------------------------------------------------- */

async function incarcaUtilizatori() {
    utilizatori = await cerere("/utilizatori");

    // Pentru fiecare utilizator facem un <option> în lista derulantă
    el("select-user").innerHTML = utilizatori
        .map(u => `<option value="${u.id}">${curata(u.nume)} (${u.obiectiv_saptamanal} min/săpt.)</option>`)
        .join("");
}

async function incarcaActivitati() {
    const activitati = await cerere("/activitati");

    // Prima opțiune e doar un text de ajutor (nu se poate alege)
    el("tip_activitate").innerHTML =
        `<option value="" disabled selected>Alege din listă...</option>` +
        activitati
            .map(a => `<option value="${a.id}">${curata(a.nume)}</option>`)
            .join("");
}


/* ----------------------------------------------------------
   3. DASHBOARD-UL UTILIZATORULUI ALES
   Se reîncarcă la: schimbare utilizator, schimbare săptămână, sesiune nouă.
   ---------------------------------------------------------- */

async function incarcaDashboard() {
    const id = userCurent();
    const user = utilizatori.find(u => u.id === id);
    if (!user) return; // nu există niciun utilizator

    // --- 3.1 Istoricul sesiunilor ---
    const sesiuni = await cerere(`/sesiuni/${id}`);

    if (sesiuni.length > 0) {
        el("tabel-sesiuni").innerHTML = sesiuni
            .map(s => `<tr>
                <td>${s.data_sesiunii}</td>
                <td><span class="badge badge-other">${curata(s.sport)}</span></td>
                <td><span class="duration-highlight">${s.durata_minute} min</span></td>
            </tr>`)
            .join("");
    } else {
        el("tabel-sesiuni").innerHTML =
            `<tr><td colspan="3" class="empty-state">
                <span class="empty-state-icon">👟</span>
                Nu există activități înregistrate încă.
            </td></tr>`;
    }

    // --- 3.2 Săptămâna afișată ---
    // Dacă nu a ales nimeni o dată, folosim data celei mai recente sesiuni
    // (lista vine sortată de server: prima = cea mai nouă), altfel azi.
    if (!el("data-saptamana").value) {
        el("data-saptamana").value = sesiuni.length > 0
            ? sesiuni[0].data_sesiunii
            : formatData(new Date());
    }
    const [start, final] = saptamana(el("data-saptamana").value);
    el("interval-saptamana").textContent = `Interval: ${start} → ${final} (Luni – Duminică)`;

    // --- 3.3 Totalul săptămânal (Cerința 2) - îl calculează serverul cu SQL ---
    const total = await cerere(`/total/${id}?data_start=${start}&data_final=${final}`);
    el("total-saptamanal").textContent = total.total_minute;
    el("obiectiv-saptamanal").textContent = user.obiectiv_saptamanal;

    // Procent din obiectiv (maxim 100 ca bara să nu iasă din cutie)
    const procent = Math.min(100, Math.round(total.total_minute / user.obiectiv_saptamanal * 100));
    el("bara-progres").style.width = procent + "%";
    el("text-progres").textContent = `Ai realizat ${procent}% din obiectivul săptămânal`;

    // --- 3.4 Predicția Random Forest + reminder (Cerința 4) ---
    try {
        const p = await cerere(`/predictie/${id}`);
        el("predictie").innerHTML =
            `<div class="procent-mare">${p.probabilitate_atingere}%</div>
             <div>șanse să atingi obiectivul</div>
             <p class="text-reminder">💡 ${curata(p.reminder)}</p>`;
    } catch (err) {
        el("predictie").textContent = "Predicția nu este disponibilă acum.";
    }

    // --- 3.5 Graficul de progres (imagine PNG făcută de server) ---
    // "?t=" + timpul curent păcălește browserul să nu folosească poza veche din memorie
    const img = el("grafic-progres");
    img.style.display = "block";
    img.onerror = () => { img.style.display = "none"; }; // utilizator fără sesiuni -> ascundem poza
    img.src = `${API}/grafic/progres/${id}?t=${Date.now()}`;
}

async function incarcaClasament() {
    const clasament = await cerere("/clasament");

    // Serverul le trimite deja ordonate descrescător după minute
    el("tabel-clasament").innerHTML = clasament
        .map((u, index) => `<tr>
            <td>${index + 1}</td>
            <td>${curata(u.nume)}</td>
            <td>${u.numar_sesiuni}</td>
            <td><span class="duration-highlight">${u.total_minute} min</span></td>
        </tr>`)
        .join("");

    el("grafic-clasament").src = `${API}/grafic/clasament?t=${Date.now()}`;
}


/* ----------------------------------------------------------
   4. FORMULARELE
   ---------------------------------------------------------- */

// 4.1 Formularul de SESIUNE NOUĂ (Cerința 1)
el("form-sesiune").addEventListener("submit", async function (e) {
    // Oprim comportamentul normal (reîncărcarea paginii)
    e.preventDefault();

    try {
        // Cerere POST: trimitem datele ca JSON
        const raspuns = await cerere("/sesiuni", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                user_id: userCurent(),
                activitate_id: Number(el("tip_activitate").value),
                durata_minute: Number(el("durata").value),
                data_sesiunii: el("data").value
            })
        });

        // Dacă am ajuns aici, serverul a salvat sesiunea (cod 200)
        afiseazaMesaj(raspuns.mesaj, "success");
        el("durata").value = "";

        // Reîmprospătăm tot ce se schimbă după o sesiune nouă
        await incarcaDashboard();
        await incarcaClasament();

    } catch (eroare) {
        // Dacă serverul a zis 400 (ex: durată negativă) ajungem aici
        // și afișăm mesajul lui în alerta roșie. Nu s-a salvat nimic.
        afiseazaMesaj(eroare.message, "error");
    }
});

// 4.2 Formularul de UTILIZATOR NOU
el("form-user").addEventListener("submit", async function (e) {
    e.preventDefault();

    try {
        const raspuns = await cerere("/utilizatori", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                nume: el("nume-user").value,
                obiectiv_saptamanal: Number(el("obiectiv-user").value)
            })
        });

        afiseazaMesaj(raspuns.mesaj, "success");
        el("form-user").reset();

        // Reîncărcăm lista și selectăm automat utilizatorul nou creat
        await incarcaUtilizatori();
        el("select-user").value = raspuns.id;
        el("data-saptamana").value = formatData(new Date()); // utilizator nou: săptămâna de azi
        await incarcaDashboard();
        await incarcaClasament();

    } catch (eroare) {
        afiseazaMesaj(eroare.message, "error");
    }
});


/* ----------------------------------------------------------
   5. EVENIMENTE: ce se întâmplă când alegi altceva
   ---------------------------------------------------------- */

// Când alegi alt utilizator: golim săptămâna ca să se aleagă automat cea potrivită
el("select-user").addEventListener("change", function () {
    el("data-saptamana").value = "";
    incarcaDashboard();
});

// Când alegi altă săptămână: reîncărcăm
el("data-saptamana").addEventListener("change", incarcaDashboard);


/* ----------------------------------------------------------
   6. PORNIREA PAGINII (rulează o singură dată, la deschidere)
   ---------------------------------------------------------- */
async function init() {
    try {
        el("data").value = formatData(new Date()); // data din formular = azi
        await incarcaUtilizatori();
        await incarcaActivitati();
        await incarcaDashboard();
        await incarcaClasament();
    } catch (eroare) {
        afiseazaMesaj(
            "Nu mă pot conecta la server. L-ai pornit? (uvicorn main:app --reload) Detalii: " + eroare.message,
            "error"
        );
    }
}

init();
