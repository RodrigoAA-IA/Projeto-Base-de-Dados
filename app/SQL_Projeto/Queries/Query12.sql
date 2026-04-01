SELECT S.source_name, COUNT(PS.people_id) AS total
FROM Source S
JOIN People_Source PS ON S.id = PS.source_id
GROUP BY S.id
ORDER BY total DESC
LIMIT 10;
