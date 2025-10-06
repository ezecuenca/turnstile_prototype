-- SQL script to add the new tables to the face_recognition database
-- Run this in your MySQL database

USE face_recognition;

-- Create department table
CREATE TABLE IF NOT EXISTS department (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL
);

-- Create failure_types table  
CREATE TABLE IF NOT EXISTS failure_types (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL
);

-- Insert some sample data for departments
INSERT INTO department (name) VALUES 
('Computer Science'),
('Information Technology'),
('Engineering'),
('Business Administration'),
('General')
ON DUPLICATE KEY UPDATE name = VALUES(name);

-- Insert some sample data for failure types
INSERT INTO failure_types (name) VALUES 
('No Face Detected'),
('Face Mismatch'),
('ID Not Found'),
('Multiple Faces'),
('Poor Image Quality'),
('System Error'),
('Spoofing Detected')
ON DUPLICATE KEY UPDATE name = VALUES(name);

-- Verify tables were created
SHOW TABLES;
SELECT * FROM department;
SELECT * FROM failure_types;
