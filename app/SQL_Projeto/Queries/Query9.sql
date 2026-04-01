SELECT country_name, life_expectancy
FROM Countries
ORDER BY CAST(life_expectancy AS INTEGER) DESC
LIMIT 15;
