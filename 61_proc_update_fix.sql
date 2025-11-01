USE matchmaker;

DROP PROCEDURE IF EXISTS proc_update_usertrait;

DELIMITER $$
CREATE PROCEDURE proc_update_usertrait(IN p_user INT)
BEGIN
  REPLACE INTO UserTrait (UserID, TraitID, Score)
  SELECT
    p_user AS UserID,
    q.TraitID,
    ROUND(
      (AVG(CASE WHEN q.ReverseScored = 1 THEN (6 - r.Value) ELSE r.Value END) - 1) * 25
    , 3) AS Score
  FROM Response r
  JOIN Question q ON q.QuestionID = r.QuestionID
  WHERE r.UserID = p_user
  GROUP BY q.TraitID;
END$$
DELIMITER ;
