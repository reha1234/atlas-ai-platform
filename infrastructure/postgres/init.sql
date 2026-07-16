-- Atlas Platform - Database Initialization
-- Creates tables for analytics dummy data

-- Employees table for analytics
CREATE TABLE IF NOT EXISTS employees (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    department VARCHAR(100) NOT NULL,
    position VARCHAR(100) NOT NULL,
    salary DECIMAL(10, 2) NOT NULL,
    hire_date DATE NOT NULL,
    is_active BOOLEAN DEFAULT TRUE
);

-- Departments summary table for analytics
CREATE TABLE IF NOT EXISTS departments (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    budget DECIMAL(12, 2) NOT NULL,
    headcount INTEGER DEFAULT 0
);

-- Insert dummy departments
INSERT INTO departments (name, budget, headcount) VALUES
    ('Engineering', 500000.00, 25),
    ('Marketing', 200000.00, 10),
    ('Sales', 300000.00, 15),
    ('HR', 150000.00, 5),
    ('Finance', 250000.00, 8)
ON CONFLICT (name) DO NOTHING;

-- Insert dummy employees
INSERT INTO employees (name, department, position, salary, hire_date) VALUES
    ('Alice Johnson', 'Engineering', 'Senior Engineer', 95000.00, '2022-01-15'),
    ('Bob Smith', 'Engineering', 'Backend Developer', 75000.00, '2022-03-01'),
    ('Charlie Brown', 'Engineering', 'Frontend Developer', 70000.00, '2023-02-10'),
    ('Diana Prince', 'Marketing', 'Marketing Manager', 80000.00, '2021-06-20'),
    ('Evan Wright', 'Marketing', 'Content Strategist', 55000.00, '2023-01-05'),
    ('Fiona Green', 'Sales', 'Sales Representative', 60000.00, '2022-08-15'),
    ('George King', 'Sales', 'Sales Lead', 85000.00, '2021-11-01'),
    ('Hannah Lee', 'HR', 'HR Specialist', 50000.00, '2023-03-12'),
    ('Ian Gray', 'Finance', 'Financial Analyst', 65000.00, '2022-05-18'),
    ('Jane Doe', 'Finance', 'Finance Manager', 90000.00, '2021-09-01')
ON CONFLICT DO NOTHING;

-- Sales table for business analytics (Single Source of Truth)
CREATE TABLE IF NOT EXISTS sales (
    id SERIAL PRIMARY KEY,
    quarter VARCHAR(10) NOT NULL,
    year INTEGER NOT NULL,
    total_amount DECIMAL(15, 2) NOT NULL,
    region VARCHAR(50) NOT NULL
);

INSERT INTO sales (quarter, year, total_amount, region) VALUES
    ('Q1', 2026, 45200000000.00, 'Jakarta'),
    ('Q1', 2026, 23100000000.00, 'Surabaya'),
    ('Q2', 2026, 48900000000.00, 'Jakarta'),
    ('Q2', 2026, 25700000000.00, 'Surabaya'),
    ('Q3', 2026, 52100000000.00, 'Jakarta'),
    ('Q4', 2026, 58300000000.00, 'Jakarta')
ON CONFLICT DO NOTHING;
