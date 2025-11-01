USE matchmaker;

-- Function: calculate compatibility
DROP FUNCTION IF EXISTS fn_compatibility;
DELIMITER //
CREATE FUNCTION fn_compatibility(u1 INT, u2 INT)
RETURNS FLOAT
DETERMINISTIC
BEGIN
  DECLARE diff FLOAT;
  SELECT 100 - AVG(ABS(ut1.Score - ut2.Score)) INTO diff
  FROM UserTrait ut1
  JOIN UserTrait ut2 ON ut1.TraitID = ut2.TraitID
  WHERE ut1.UserID = u1 AND ut2.UserID = u2;
  RETURN IFNULL(diff, 0);
END;
//
DELIMITER ;

-- Procedure: get top matches
DROP PROCEDURE IF EXISTS proc_get_top_matches;
DELIMITER //
CREATE PROCEDURE proc_get_top_matches(IN uid INT, IN limitCount INT)
BEGIN
  SELECT u.UserID, u.FullName,
         ROUND(fn_compatibility(uid, u.UserID),2) AS TraitSimilarity,
         COUNT(DISTINCT i.PreferenceID) AS SharedInterests
  FROM User u
  LEFT JOIN Preference i ON i.UserID = u.UserID
  WHERE u.UserID != uid
  GROUP BY u.UserID
  ORDER BY TraitSimilarity DESC
  LIMIT limitCount;
END;
//
DELIMITER ;
