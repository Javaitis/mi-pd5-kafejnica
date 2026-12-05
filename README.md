# Kafejnīca „Pupiņa”: pasūtījumu tīmekļa lietotne

Vienkārša tīmekļa lietotne kafejnīcai: klients pārlūkā redz ēdienkarti, izvēlas ēdienus un
daudzumu, nosūta pasūtījumu un pēc pasūtījuma numura pārbauda, vai tas ir gatavs.
Barista maina pasūtījuma statusu ar REST API.

Prasības: [prasibas.md](prasibas.md) (ar precizējumiem P1–P5).

## Tehnoloģijas

- Saskarne: HTML, CSS, parasts JavaScript (`fetch`), bez bibliotēkām
- Serveris: Python 3 + Flask
- Datu bāze: SQLite (Python modulis `sqlite3`)

## Uzstādīšana

Vajadzīgs Python 3 un Git.

```
git clone https://github.com/Javaitis/mi-pd5-kafejnica.git
cd mi-pd5-kafejnica
python -m pip install -r requirements.txt
```

Windows datorā `python` vietā var būt jāraksta `py`.

## Palaišana

```
python app.py
```

Pēc tam pārlūkā atver <http://127.0.0.1:5000>. Serveri aptur ar `Ctrl+C`.

Pirmajā palaišanā automātiski tiek izveidots datubāzes fails `kafejnica.db`
(no `shema.sql` un `sakuma_dati.sql`). Lai atgrieztos pie sākuma datiem, aptur serveri
un izdzēs `kafejnica.db`.

## Testi

```
python testi.py          # visi 26 testi
python testi.py db       # datu bāzes shēma (7)
python testi.py sql      # SQL vaicājumi (3)
python testi.py api      # REST API (13)
python testi.py ui       # saskarnes faili (3)
```

SQL vaicājuma izpilde ar sākuma datiem:

```
python palaist_sql.py vaicajumi/v1.sql
```

Ja Windows terminālī rodas kļūda `UnicodeEncodeError` (latviešu burti), vispirms izpildi
PowerShell terminālī `$env:PYTHONIOENCODING="utf-8"` un palaid komandu vēlreiz.

## Failu struktūra

| Fails | Saturs |
|---|---|
| `app.py` | Flask serveris: REST API un statiskie faili |
| `shema.sql` | Datu bāzes tabulas un ierobežojumi |
| `sakuma_dati.sql` | Sākuma dati: 8 ēdieni, 5 pasūtījumi, 10 rindas |
| `vaicajumi/v1.sql` | Ēdienkarte (pieejamie ēdieni) |
| `vaicajumi/v2.sql` | Katra pasūtījuma kopsumma |
| `vaicajumi/v3.sql` | Trīs visvairāk pārdotie ēdieni |
| `static/index.html` | Lapas saturs |
| `static/style.css` | Lapas izskats |
| `static/app.js` | Lapas darbības (izsauc REST API) |
| `testi.py` | 26 automātiskie testi |
| `palaist_sql.py` | Palīgrīks SQL vaicājumu izpildei |
| `prasibas.md` | Lietotnes prasības un precizējumi |
| `AGENTS.md` | Noteikumi MI aģentam |
| `uzvednes.md` | Uzvedņu veidnes darbam ar MI aģentu |

## REST API

Visi pieprasījumi un atbildes ir JSON formātā. Naudas summas ir centos.
Kļūdas atbilde: `{"kluda": "<paskaidrojums>"}`.

| Metode un adrese | Ko dara | Statusa kodi |
|---|---|---|
| `GET /api/edieni` | Pieejamo ēdienu saraksts, kārtots pēc kategorijas un cenas | 200 |
| `POST /api/pasutijumi` | Izveido pasūtījumu, piemēram, `{"klients": "Marta", "rindas": [{"ediena_id": 2, "daudzums": 2}]}` | 201, 400 |
| `GET /api/pasutijumi/<id>` | Viens pasūtījums ar rindām un kopsummu | 200, 404 |
| `PATCH /api/pasutijumi/<id>` | Maina statusu par vienu soli uz priekšu, piemēram, `{"statuss": "gatavo"}` | 200, 400, 404 |

Statusu secība: `jauns` → `gatavo` → `gatavs` → `izsniegts`.
