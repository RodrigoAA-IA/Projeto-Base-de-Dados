SELECT citizenship, full_name,
MAX(CAST(wealth AS INTEGER)) AS max_wealth
FROM People
GROUP BY citizenship
ORDER BY max_wealth DESC;
