-- v2: katra pasūtījuma kopsumma centos.
SELECT p.id,                                         -- pasūtījuma numurs
       p.klients,                                    -- klienta vārds
       SUM(r.daudzums * r.cena_centi) AS kopsumma_centi  -- saskaita daudzums × cena visām rindām
FROM pasutijumi AS p                                 -- ņem pasūtījumus
JOIN pasutijuma_rindas AS r ON r.pasutijuma_id = p.id  -- pievieno katram pasūtījumam tā rindas
GROUP BY p.id, p.klients                             -- vienā grupā visas viena pasūtījuma rindas
ORDER BY p.id;                                       -- kārto pēc pasūtījuma numura
