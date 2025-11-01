USE matchmaker;

-- Add Role column to User (if not already present)
ALTER TABLE `User`
ADD COLUMN Role VARCHAR(16) NOT NULL DEFAULT 'user';

-- Make sure there is an admin account (adjust email/id as per your seed)
UPDATE `User` SET Role='admin' WHERE Email='admin@matchmaker.local';

-- If admin user doesn't exist, insert a minimal admin (for demo purpose)
INSERT INTO `User` (FullName, Email, PasswordHash, Gender, BirthDate, Campus, Role)
SELECT 'Admin User', 'admin@matchmaker.local', REPEAT('a',64), 'prefer_not_say', '2000-01-01', 'N/A', 'admin'
WHERE NOT EXISTS (SELECT 1 FROM `User` WHERE Email='admin@matchmaker.local');
