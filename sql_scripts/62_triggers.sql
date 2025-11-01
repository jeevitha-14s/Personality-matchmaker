USE matchmaker;

DROP TRIGGER IF EXISTS prevent_self_block;
DELIMITER //
CREATE TRIGGER prevent_self_block
BEFORE INSERT ON Blocklist
FOR EACH ROW
BEGIN
  IF NEW.UserID = NEW.BlockedUserID THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'User cannot block themselves';
  END IF;
END;
//
DELIMITER ;

DROP TRIGGER IF EXISTS after_response_insert;
DELIMITER //
CREATE TRIGGER after_response_insert
AFTER INSERT ON Response
FOR EACH ROW
BEGIN
  REPLACE INTO UserTrait (UserID, TraitID, Score)
  SELECT 
    NEW.UserID, q.TraitID,
    ROUND((AVG(
      CASE WHEN q.ReverseScored=1 THEN (6-r.Value) ELSE r.Value END
    ) - 1) * 25, 3)
  FROM Response r
  JOIN Question q ON q.QuestionID = r.QuestionID
  WHERE r.UserID = NEW.UserID
  GROUP BY q.TraitID;
END;
//
DELIMITER ;
