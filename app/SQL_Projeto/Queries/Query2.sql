SELECT citizenship AS country, COUNT(*) AS total
FROM People
GROUP BY citizenship
ORDER BY total DESC;




