USE matchmaker;

INSERT INTO Trait (TraitName) VALUES
('Openness'), ('Conscientiousness'), ('Extraversion'),
('Agreeableness'), ('Neuroticism');

INSERT INTO User (FullName, Email, PasswordHash, Gender, BirthDate, Campus, Role)
VALUES
('Admin User', 'admin@matchmaker.local', 'admin123', 'prefer_not_say', '2000-01-01', 'PESU', 'admin'),
('Rahul Sharma', 'rahul@gmail.com', 'rahul123', 'male', '2003-05-12', 'PESU', 'user'),
('Aditi Rao', 'aditi@gmail.com', 'aditi123', 'female', '2003-08-02', 'PESU', 'user');

INSERT INTO Question (Text, TraitID, ReverseScored) VALUES
('I enjoy new experiences', 1, 0),
('I complete tasks on time', 2, 0),
('I am outgoing and sociable', 3, 0),
('I sympathize with others feelings', 4, 0),
('I get nervous easily', 5, 0);
