SELECT id, full_name, wealth, citizenship
FROM People
ORDER BY CAST(wealth AS INTEGER) DESC
LIMIT 10;






