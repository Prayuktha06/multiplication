-- ============================================================
-- Multiplication of Two Numbers Using Client-Server Architecture
-- MySQL Database Setup Script
-- ============================================================

-- 1. Create the database
CREATE DATABASE IF NOT EXISTS calculator_db;

-- 2. Select the database
USE calculator_db;

-- 3. Create the multiplication table
CREATE TABLE IF NOT EXISTS multiplication (
    id INT AUTO_INCREMENT PRIMARY KEY,
    num1 INT NOT NULL,
    num2 INT NOT NULL,
    result INT NOT NULL
);

-- 4. (Optional) Sample verification queries
-- INSERT INTO multiplication (num1, num2, result) VALUES (10, 5, 50);
-- INSERT INTO multiplication (num1, num2, result) VALUES (20, 30, 600);
-- INSERT INTO multiplication (num1, num2, result) VALUES (15, 25, 375);

-- 5. View all stored records
SELECT * FROM multiplication;
