-- v3: trīs visvairāk pārdotie ēdieni.
SELECT e.nosaukums,                                  -- ēdiena nosaukums
       SUM(r.daudzums) AS pardots                    -- cik gabalu pārdots kopā
FROM pasutijuma_rindas AS r                          -- ņem visas pasūtījumu rindas
JOIN edieni AS e ON e.id = r.ediena_id               -- pievieno ēdiena nosaukumu
GROUP BY e.id, e.nosaukums                           -- vienā grupā visas viena ēdiena rindas
ORDER BY pardots DESC, e.nosaukums                   -- vispirms visvairāk pārdotie, vienādus pēc nosaukuma
LIMIT 3;                                             -- tikai pirmie trīs
