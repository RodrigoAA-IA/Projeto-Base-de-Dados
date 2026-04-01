SELECT P.full_name, I.industry_name
FROM People P
LEFT JOIN Industry I ON I.id = P.industry_id
ORDER BY P.full_name;
