USE matchmaker;

-- CREATE
INSERT INTO Preference (UserID, PreferredGender, PreferredAgeMin, PreferredAgeMax, CampusPreference)
VALUES (2, 'female', 20, 25, 'PESU');

-- READ
SELECT * FROM User;

-- UPDATE
UPDATE User SET Campus = 'PES University' WHERE UserID = 2;

-- DELETE
DELETE FROM Preference WHERE UserID = 2;
