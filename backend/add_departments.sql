-- SQL script to add department data to the face_recognition database
USE face_recognition;

-- Insert the new department data
INSERT INTO department (name) VALUES 
('Computer Studies Program'),
('Arts and Science Program'),
('Teachers Education Program'),
('Criminal Justice Education Program'),
('Nursing Program'),
('Accountancy Program'),
('Tourism and Hospitality Management Program')
ON DUPLICATE KEY UPDATE name = VALUES(name);

-- Verify the departments were added
SELECT * FROM department ORDER BY id;
