-- SQL script to add failure type data to the face_recognition database
USE face_recognition;

-- Insert the new failure types
INSERT INTO failure_types (name) VALUES 
('No Face Detected'),
('Face Mismatch'),
('ID Not Found'),
('Multiple Faces Detected'),
('Poor Image Quality'),
('System Error'),
('Spoofing Detected'),
('Camera Error'),
('Network Timeout'),
('Invalid Image Format'),
('Face Too Small'),
('Face Too Large'),
('Blurry Image'),
('Low Light Conditions'),
('Face Partially Obscured'),
('Database Connection Error'),
('Authentication Failed'),
('Hardware Malfunction')
ON DUPLICATE KEY UPDATE name = VALUES(name);

-- Verify the failure types were added
SELECT * FROM failure_types ORDER BY id;
