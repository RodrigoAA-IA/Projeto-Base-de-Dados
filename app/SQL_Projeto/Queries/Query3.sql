SELECT citizenship, AVG(CAST(wealth AS INTEGER)) AS avg_wealth
FROM People
GROUP BY citizenship
ORDER BY avg_wealth DESC;

