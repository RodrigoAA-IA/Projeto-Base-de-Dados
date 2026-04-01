SELECT 
CASE 
    WHEN CAST(age AS INTEGER) < 40 THEN 'Menos de 40'
    WHEN CAST(age AS INTEGER) BETWEEN 40 AND 60 THEN '40–60'
    WHEN CAST(age AS INTEGER) BETWEEN 60 AND 80 THEN '60–80'
    ELSE 'Mais de 80'
    END AS faixa_etaria,
        COUNT(*) AS total
FROM People
GROUP BY faixa_etaria;
