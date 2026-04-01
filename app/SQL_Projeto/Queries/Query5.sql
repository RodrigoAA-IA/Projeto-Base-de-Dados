SELECT C.country_name, C.gdp_country, COUNT(P.id) AS total
FROM Countries C
LEFT JOIN Residences R ON R.country_id = C.id
LEFT JOIN People P ON P.residence_id = R.id
GROUP BY C.id
ORDER BY CAST(C.gdp_country AS INTEGER) DESC;
