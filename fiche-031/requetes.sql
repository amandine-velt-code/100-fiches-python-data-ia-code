-- 1. Filtrer et trier
SELECT plante, variete, hauteur_cm
FROM releves
WHERE azote = 'oui' AND hauteur_cm > 45
ORDER BY hauteur_cm DESC;

-- 2. Grouper, puis filtrer les groupes
SELECT variete,
       COUNT(*)                  AS lignes,
       COUNT(hauteur_cm)         AS n,
       ROUND(AVG(hauteur_cm), 1) AS moyenne
FROM releves
GROUP BY variete
HAVING AVG(hauteur_cm) > 43;

-- 3. Joindre : plantes sans description de sol
SELECT r.plante, r.parcelle, p.sol
FROM releves AS r
LEFT JOIN parcelles AS p
       ON r.parcelle = p.parcelle
WHERE p.sol IS NULL;
