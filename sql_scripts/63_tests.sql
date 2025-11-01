-- 63_tests.sql
USE matchmaker;

-- 1) show function & proc created
SHOW FUNCTION STATUS WHERE Db = 'matchmaker';
SHOW PROCEDURE STATUS WHERE Db = 'matchmaker';

-- 2) Show create statements (for screenshots)
SHOW CREATE FUNCTION fn_compatibility\G
SHOW CREATE PROCEDURE proc_get_top_matches\G
SHOW CREATE PROCEDURE proc_update_usertrait\G

-- 3) Test function
SELECT fn_compatibility(1,2) AS Compatibility_1_2, fn_compatibility(1,4) AS Compatibility_1_4;

-- 4) Test procedure (top matches)
CALL proc_get_top_matches(1,5);

-- 5) Test trigger: insert a new response for user 1 (will fire trigger and update UserTrait)
-- Choose a question id that exists, e.g., QuestionID = 3 (update according to your DB)
INSERT INTO Response (UserID, QuestionID, Value) VALUES (1, 3, 5);

-- Show updated UserTrait for user 1
SELECT * FROM UserTrait WHERE UserID = 1 ORDER BY TraitID;

-- 6) Test prevent_self_block trigger (should fail)
INSERT INTO Blocklist (UserID, BlockedUserID) VALUES (1,1);
-- Show Blocklist rows (if the previous fails, it won't insert)
SELECT * FROM Blocklist WHERE UserID = 1;

-- 7) Optional manual recompute (proc_update_usertrait)
CALL proc_update_usertrait(1);
SELECT * FROM UserTrait WHERE UserID = 1 ORDER BY TraitID;
