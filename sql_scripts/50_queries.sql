USE matchmaker;

-- JOIN Query
SELECT u.FullName, t.TraitName, ut.Score
FROM UserTrait ut
JOIN User u ON ut.UserID = u.UserID
JOIN Trait t ON ut.TraitID = t.TraitID;

-- AGGREGATE Query
SELECT t.TraitName, ROUND(AVG(ut.Score), 2) AS AvgScore
FROM UserTrait ut
JOIN Trait t ON ut.TraitID = t.TraitID
GROUP BY ut.TraitID;

-- NESTED Query
SELECT FullName
FROM User
WHERE UserID IN (
  SELECT User2ID
  FROM MatchHistory
  WHERE CompatibilityScore > 80
);
