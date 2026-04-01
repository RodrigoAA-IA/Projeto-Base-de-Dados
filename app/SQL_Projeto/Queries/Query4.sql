SELECT id, full_name, age, wealth
FROM People
WHERE CAST(age AS INTEGER) > 80
ORDER BY CAST(wealth AS INTEGER) DESC;
