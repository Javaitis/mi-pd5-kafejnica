-- Kafejnīcas „Pupiņa” datu bāzes shēma (SQLite).
-- Izpilda pirms sakuma_dati.sql. Naudas summas glabā centos (veseli skaitļi).

-- Ēdienkarte: viena rinda = viens ēdiens vai dzēriens.
CREATE TABLE edieni (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,              -- numurs, piešķir automātiski
    nosaukums   TEXT    NOT NULL UNIQUE,                        -- obligāts, nevar atkārtoties
    kategorija  TEXT    NOT NULL
                CHECK (kategorija IN ('dzēriens', 'ēdiens', 'deserts')),  -- tikai 3 vērtības
    cena_centi  INTEGER NOT NULL CHECK (cena_centi > 0),        -- cena centos, lielāka par 0
    pieejams    INTEGER NOT NULL DEFAULT 1
                CHECK (pieejams IN (0, 1))                      -- 1 = pieejams, 0 = nav
);

-- Pasūtījumi: viena rinda = viens klienta pasūtījums.
CREATE TABLE pasutijumi (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    klients    TEXT    NOT NULL,                                -- klienta vārds
    izveidots  TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),  -- izveides laiks
    statuss    TEXT    NOT NULL DEFAULT 'jauns'
               CHECK (statuss IN ('jauns', 'gatavo', 'gatavs', 'izsniegts'))
);

-- Pasūtījuma rindas: viena rinda = viens ēdiens vienā pasūtījumā.
CREATE TABLE pasutijuma_rindas (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    pasutijuma_id  INTEGER NOT NULL REFERENCES pasutijumi (id),  -- ārējā atslēga uz pasūtījumu
    ediena_id      INTEGER NOT NULL REFERENCES edieni (id),      -- ārējā atslēga uz ēdienu
    daudzums       INTEGER NOT NULL CHECK (daudzums BETWEEN 1 AND 10),
    cena_centi     INTEGER NOT NULL                              -- cena pasūtīšanas brīdī
);
