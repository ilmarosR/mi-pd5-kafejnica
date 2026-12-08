SELECT p.id, p.klients, COALESCE(SUM(r.daudzums * r.cena_centi), 0) AS kopsumma_centi -- Atlasa numuru, klientu un rindu kopsummu; bez rindām summa ir nulle.
FROM pasutijumi AS p -- Nolasa visus pasūtījumus, saīsināti apzīmējot tabulu ar p.
LEFT JOIN pasutijuma_rindas AS r ON r.pasutijuma_id = p.id -- Pievieno pasūtījuma rindas, saglabājot arī pasūtījumus bez rindām.
GROUP BY p.id, p.klients -- Apvieno viena pasūtījuma rindas, lai aprēķinātu tā kopsummu.
ORDER BY p.id ASC; -- Kārto pēc pasūtījuma numura augošā secībā.
