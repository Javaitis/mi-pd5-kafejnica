-- v1: ēdienkarte – visi pieejamie ēdieni.
SELECT nosaukums, kategorija, cena_centi   -- kuras kolonnas rādīt
FROM edieni                                -- no tabulas edieni
WHERE pieejams = 1                         -- tikai pieejamie ēdieni
ORDER BY kategorija, cena_centi;           -- vispirms pēc kategorijas, tad pēc cenas augoši
