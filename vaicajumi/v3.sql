SELECT e.nosaukums, SUM(r.daudzums) AS pardots -- Atlasa ēdiena nosaukumu un saskaita pārdotās vienības.
FROM edieni AS e -- Nolasa ēdienu tabulu, saīsināti apzīmējot to ar e.
JOIN pasutijuma_rindas AS r ON r.ediena_id = e.id -- Katram ēdienam pievieno tā pasūtījumu rindas.
GROUP BY e.id, e.nosaukums -- Apvieno viena ēdiena rindas, lai saskaitītu daudzumus.
ORDER BY pardots DESC, e.nosaukums ASC -- Kārto pēc pārdotā daudzuma dilstoši; vienāda daudzuma gadījumā pēc nosaukuma augoši.
LIMIT 3; -- Atstāj tikai pirmos trīs ēdienus.
