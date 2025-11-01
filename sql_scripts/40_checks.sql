USE matchmaker;

-- Test duplicate constraint
INSERT INTO Response (UserID, QuestionID, Value) VALUES (2, 1, 5);
INSERT INTO Response (UserID, QuestionID, Value) VALUES (2, 1, 4);  -- should fail

-- Invalid value test
INSERT INTO Response (UserID, QuestionID, Value) VALUES (2, 2, 10); -- should fail
cd