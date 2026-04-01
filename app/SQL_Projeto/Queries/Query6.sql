SELECT full_name, wealth, citizenship
FROM People
WHERE gender = 'F'
ORDER BY CAST(wealth AS INTEGER) DESC;
