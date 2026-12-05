// Kafejnīcas „Pupiņa” lapas darbības: ēdienkarte, pasūtīšana, statusa pārbaude.

// Kategoriju virsraksti un secība ēdienkartē
const KATEGORIJAS = [
  ["dzēriens", "Dzērieni"],
  ["ēdiens", "Ēdieni"],
  ["deserts", "Deserti"],
];

let edieni = []; // ēdienkarte no servera

// Centi → teksts „12,34 €”
function formatetCenu(centi) {
  return (centi / 100).toFixed(2).replace(".", ",") + " €";
}

// Izveido HTML elementu ar klasi un tekstu
function elements(tags, klase, teksts) {
  const el = document.createElement(tags);
  if (klase) el.className = klase;
  if (teksts !== undefined) el.textContent = teksts;
  return el;
}

// Nolasa daudzumu no lauka; nederīgu vērtību skaita kā 0
function daudzums(lauks) {
  const n = Number(lauks.value);
  return Number.isInteger(n) && n > 0 ? n : 0;
}

// ---------- Ēdienkarte (GET /api/edieni) ----------

async function ieladetEdienkarti() {
  const sadala = document.getElementById("edienkarte");
  try {
    const atb = await fetch("/api/edieni");
    if (!atb.ok) throw new Error();
    edieni = await atb.json();
  } catch {
    sadala.querySelector(".info").textContent = "Ēdienkarti neizdevās ielādēt.";
    sadala.querySelector(".info").className = "kluda";
    return;
  }
  sadala.querySelector(".info").remove();

  for (const [kategorija, virsraksts] of KATEGORIJAS) {
    const saja = edieni.filter((e) => e.kategorija === kategorija);
    if (saja.length === 0) continue;
    sadala.append(elements("h3", "kategorija", virsraksts));
    for (const e of saja) {
      const rinda = elements("div", "ediens");
      const id = "daudzums-" + e.id;
      const nosaukums = elements("label", "ediens-nosaukums", e.nosaukums);
      nosaukums.htmlFor = id;
      const lauks = document.createElement("input");
      Object.assign(lauks, { type: "number", id, min: 0, max: 10, step: 1, value: 0 });
      lauks.defaultValue = 0; // pēc formas notīrīšanas lauks atkal rāda 0
      lauks.className = "ediens-daudzums";
      lauks.dataset.edienaId = e.id;
      lauks.addEventListener("input", atjaunotKopsummu);
      rinda.append(nosaukums, elements("span", "ediens-cena", formatetCenu(e.cena_centi)), lauks);
      sadala.append(rinda);
    }
  }
}

// Pārrēķina „Kopā: …”, mainot daudzumus
function atjaunotKopsummu() {
  let summa = 0;
  for (const lauks of document.querySelectorAll(".ediens-daudzums")) {
    const e = edieni.find((x) => x.id === Number(lauks.dataset.edienaId));
    summa += daudzums(lauks) * e.cena_centi;
  }
  document.getElementById("kopa").textContent = "Kopā: " + formatetCenu(summa);
}

// ---------- Pasūtīšana (POST /api/pasutijumi) ----------

async function nosutitPasutijumu(notikums) {
  notikums.preventDefault();
  const zinojums = document.getElementById("pasutijuma-zinojums");
  const rindas = [];
  for (const lauks of document.querySelectorAll(".ediens-daudzums")) {
    const n = Number(lauks.value);
    if (n > 0) { // tikai ēdieni ar daudzumu > 0; pārējo (piem. 11) pārbauda serveris
      rindas.push({ ediena_id: Number(lauks.dataset.edienaId), daudzums: n });
    }
  }
  const dati = { klients: document.getElementById("klients").value, rindas };

  try {
    const atb = await fetch("/api/pasutijumi", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(dati),
    });
    const j = await atb.json();
    if (atb.status === 201) {
      zinojums.className = "zinojums veiksme";
      zinojums.textContent =
        `Pasūtījums Nr. ${j.id} pieņemts. Kopā ${formatetCenu(j.kopsumma_centi)}.`;
      notikums.target.reset(); // notīra vārdu un daudzumus
      atjaunotKopsummu();
    } else {
      zinojums.className = "zinojums kluda";
      zinojums.textContent = j.kluda || "Pasūtījumu neizdevās nosūtīt.";
    }
  } catch {
    zinojums.className = "zinojums kluda";
    zinojums.textContent = "Neizdevās sazināties ar serveri.";
  }
}

// ---------- Statusa pārbaude (GET /api/pasutijumi/<id>) ----------

async function parbauditStatusu(notikums) {
  notikums.preventDefault();
  const rezultats = document.getElementById("statusa-rezultats");
  const nr = document.getElementById("pasutijuma-nr").value.trim();
  rezultats.replaceChildren();

  if (!/^\d+$/.test(nr)) {
    rezultats.append(elements("p", "kluda", "Ievadi pasūtījuma numuru."));
    return;
  }
  try {
    const atb = await fetch("/api/pasutijumi/" + nr);
    if (atb.status === 404) {
      rezultats.append(elements("p", "kluda", "Pasūtījums nav atrasts"));
      return;
    }
    const p = await atb.json();
    if (!atb.ok) {
      rezultats.append(elements("p", "kluda", p.kluda || "Statusu neizdevās pārbaudīt."));
      return;
    }
    const virsraksts = elements("p", "statusa-virsraksts");
    virsraksts.append(`Pasūtījums Nr. ${p.id} (${p.klients}): `, elements("strong", "", p.statuss));
    const saraksts = elements("ul", "statusa-rindas");
    for (const r of p.rindas) {
      saraksts.append(elements("li", "",
        `${r.nosaukums} × ${r.daudzums} – ${formatetCenu(r.daudzums * r.cena_centi)}`));
    }
    rezultats.append(virsraksts, saraksts,
      elements("p", "kopa", "Kopā: " + formatetCenu(p.kopsumma_centi)));
  } catch {
    rezultats.append(elements("p", "kluda", "Neizdevās sazināties ar serveri."));
  }
}

// ---------- Sākums ----------

document.getElementById("pasutijuma-forma").addEventListener("submit", nosutitPasutijumu);
document.getElementById("statusa-forma").addEventListener("submit", parbauditStatusu);
ieladetEdienkarti();
