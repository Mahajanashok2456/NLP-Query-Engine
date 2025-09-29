-- Initialize the employee database with sample data

-- Create database if it doesn't exist
CREATE DATABASE IF NOT EXISTS employee_db;

-- Use the employee database
\c employee_db;

-- Create employees table
CREATE TABLE IF NOT EXISTS employees (
    id SERIAL PRIMARY KEY,
    employee_id VARCHAR(20) UNIQUE NOT NULL,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(20),
    hire_date DATE NOT NULL,
    department_id INTEGER,
    position VARCHAR(100),
    salary DECIMAL(10,2),
    manager_id INTEGER,
    location VARCHAR(100),
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create departments table
CREATE TABLE IF NOT EXISTS departments (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    manager_id INTEGER,
    budget DECIMAL(12,2),
    location VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create projects table
CREATE TABLE IF NOT EXISTS projects (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    department_id INTEGER,
    start_date DATE,
    end_date DATE,
    budget DECIMAL(12,2),
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create employee_projects table (many-to-many relationship)
CREATE TABLE IF NOT EXISTS employee_projects (
    id SERIAL PRIMARY KEY,
    employee_id INTEGER NOT NULL,
    project_id INTEGER NOT NULL,
    role VARCHAR(50),
    start_date DATE,
    end_date DATE,
    hours_allocated INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(employee_id, project_id)
);

-- Create performance_reviews table
CREATE TABLE IF NOT EXISTS performance_reviews (
    id SERIAL PRIMARY KEY,
    employee_id INTEGER NOT NULL,
    review_date DATE NOT NULL,
    rating DECIMAL(3,2),
    comments TEXT,
    goals TEXT,
    reviewer_id INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Add foreign key constraints
ALTER TABLE employees ADD CONSTRAINT fk_employees_department 
    FOREIGN KEY (department_id) REFERENCES departments(id);

ALTER TABLE employees ADD CONSTRAINT fk_employees_manager 
    FOREIGN KEY (manager_id) REFERENCES employees(id);

ALTER TABLE departments ADD CONSTRAINT fk_departments_manager 
    FOREIGN KEY (manager_id) REFERENCES employees(id);

ALTER TABLE projects ADD CONSTRAINT fk_projects_department 
    FOREIGN KEY (department_id) REFERENCES departments(id);

ALTER TABLE employee_projects ADD CONSTRAINT fk_employee_projects_employee 
    FOREIGN KEY (employee_id) REFERENCES employees(id);

ALTER TABLE employee_projects ADD CONSTRAINT fk_employee_projects_project 
    FOREIGN KEY (project_id) REFERENCES projects(id);

ALTER TABLE performance_reviews ADD CONSTRAINT fk_performance_reviews_employee 
    FOREIGN KEY (employee_id) REFERENCES employees(id);

ALTER TABLE performance_reviews ADD CONSTRAINT fk_performance_reviews_reviewer 
    FOREIGN KEY (reviewer_id) REFERENCES employees(id);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_employees_department ON employees(department_id);
CREATE INDEX IF NOT EXISTS idx_employees_manager ON employees(manager_id);
CREATE INDEX IF NOT EXISTS idx_employees_hire_date ON employees(hire_date);
CREATE INDEX IF NOT EXISTS idx_employees_status ON employees(status);
CREATE INDEX IF NOT EXISTS idx_projects_department ON projects(department_id);
CREATE INDEX IF NOT EXISTS idx_projects_status ON projects(status);
CREATE INDEX IF NOT EXISTS idx_employee_projects_employee ON employee_projects(employee_id);
CREATE INDEX IF NOT EXISTS idx_employee_projects_project ON employee_projects(project_id);
CREATE INDEX IF NOT EXISTS idx_performance_reviews_employee ON performance_reviews(employee_id);
CREATE INDEX IF NOT EXISTS idx_performance_reviews_date ON performance_reviews(review_date);

-- Insert sample departments
INSERT INTO departments (name, description, budget, location) VALUES
('Human Resources', 'Human resources and employee management', 500000.00, 'New York'),
('Information Technology', 'IT infrastructure and software development', 2000000.00, 'San Francisco'),
('Marketing', 'Marketing and brand management', 800000.00, 'Chicago'),
('Sales', 'Sales and customer acquisition', 1200000.00, 'Los Angeles'),
('Finance', 'Financial management and accounting', 600000.00, 'New York'),
('Operations', 'Operations and process management', 900000.00, 'Houston')
ON CONFLICT DO NOTHING;

-- Insert sample employees
INSERT INTO employees (employee_id, first_name, last_name, email, phone, hire_date, department_id, position, salary, location, status) VALUES
('EMP001', 'John', 'Doe', 'john.doe@company.com', '555-0101', '2020-01-15', 2, 'Senior Software Engineer', 95000.00, 'San Francisco', 'active'),
('EMP002', 'Jane', 'Smith', 'jane.smith@company.com', '555-0102', '2019-03-22', 1, 'HR Manager', 85000.00, 'New York', 'active'),
('EMP003', 'Mike', 'Johnson', 'mike.johnson@company.com', '555-0103', '2021-06-10', 4, 'Sales Representative', 70000.00, 'Los Angeles', 'active'),
('EMP004', 'Sarah', 'Wilson', 'sarah.wilson@company.com', '555-0104', '2020-09-05', 3, 'Marketing Specialist', 65000.00, 'Chicago', 'active'),
('EMP005', 'David', 'Brown', 'david.brown@company.com', '555-0105', '2018-11-12', 5, 'Financial Analyst', 75000.00, 'New York', 'active'),
('EMP006', 'Lisa', 'Davis', 'lisa.davis@company.com', '555-0106', '2022-02-28', 2, 'Software Developer', 80000.00, 'San Francisco', 'active'),
('EMP007', 'Tom', 'Miller', 'tom.miller@company.com', '555-0107', '2021-04-18', 6, 'Operations Manager', 90000.00, 'Houston', 'active'),
('EMP008', 'Amy', 'Garcia', 'amy.garcia@company.com', '555-0108', '2020-07-30', 3, 'Content Manager', 60000.00, 'Chicago', 'active'),
('EMP009', 'Chris', 'Martinez', 'chris.martinez@company.com', '555-0109', '2019-12-03', 4, 'Account Executive', 78000.00, 'Los Angeles', 'active'),
('EMP010', 'Emma', 'Anderson', 'emma.anderson@company.com', '555-0110', '2021-08-14', 1, 'HR Specialist', 55000.00, 'New York', 'active'),
('EMP011', 'Ryan', 'Taylor', 'ryan.taylor@company.com', '555-0111', '2020-05-25', 2, 'DevOps Engineer', 105000.00, 'San Francisco', 'active'),
('EMP012', 'Megan', 'Thomas', 'megan.thomas@company.com', '555-0112', '2022-01-10', 5, 'Senior Accountant', 82000.00, 'New York', 'active')
ON CONFLICT (employee_id) DO NOTHING;

-- Update manager relationships
UPDATE employees SET manager_id = 2 WHERE employee_id = 'EMP010';
UPDATE employees SET manager_id = 1 WHERE employee_id IN ('EMP006', 'EMP011');
UPDATE employees SET manager_id = 7 WHERE department_id = 6;

-- Update department managers
UPDATE departments SET manager_id = 2 WHERE id = 1;
UPDATE departments SET manager_id = 1 WHERE id = 2;
UPDATE departments SET manager_id = 4 WHERE id = 3;
UPDATE departments SET manager_id = 3 WHERE id = 4;
UPDATE departments SET manager_id = 5 WHERE id = 5;
UPDATE departments SET manager_id = 7 WHERE id = 6;

-- Insert sample projects
INSERT INTO projects (name, description, department_id, start_date, end_date, budget, status) VALUES
('Website Redesign', 'Complete redesign of company website', 2, '2023-01-01', '2023-06-30', 150000.00, 'active'),
('Employee Training Program', 'Comprehensive training program for new hires', 1, '2023-02-01', '2023-12-31', 75000.00, 'active'),
('Marketing Campaign 2023', 'Annual marketing campaign for product launch', 3, '2023-03-01', '2023-09-30', 200000.00, 'active'),
('Sales Analytics Platform', 'New analytics platform for sales team', 4, '2023-01-15', '2023-08-15', 180000.00, 'active'),
('Financial Reporting System', 'Automated financial reporting system', 5, '2023-02-15', '2023-10-15', 120000.00, 'active'),
('Process Optimization', 'Operations process improvement initiative', 6, '2023-03-15', '2023-11-15', 95000.00, 'active')
ON CONFLICT DO NOTHING;

-- Insert employee-project assignments
INSERT INTO employee_projects (employee_id, project_id, role, start_date, hours_allocated) VALUES
(1, 1, 'Lead Developer', '2023-01-01', 40),
(6, 1, 'Frontend Developer', '2023-01-01', 30),
(11, 1, 'DevOps Support', '2023-01-01', 20),
(2, 2, 'Project Manager', '2023-02-01', 25),
(10, 2, 'Training Coordinator', '2023-02-01', 35),
(4, 3, 'Campaign Manager', '2023-03-01', 40),
(8, 3, 'Content Creator', '2023-03-01', 30),
(3, 4, 'Business Analyst', '2023-01-15', 25),
(9, 4, 'User Researcher', '2023-01-15', 35),
(5, 5, 'System Architect', '2023-02-15', 40),
(12, 5, 'Database Designer', '2023-02-15', 30),
(7, 6, 'Project Lead', '2023-03-15', 40)
ON CONFLICT (employee_id, project_id) DO NOTHING;

-- Insert sample performance reviews
INSERT INTO performance_reviews (employee_id, review_date, rating, comments, goals, reviewer_id) VALUES
(1, '2023-01-15', 4.5, 'Excellent performance on the website redesign project. Strong technical skills and leadership.', 'Lead the next major system upgrade', 2),
(2, '2023-01-20', 4.2, 'Great management skills and employee relations. Good progress on training initiatives.', 'Implement new HR software system', 1),
(3, '2023-02-01', 3.8, 'Good sales performance. Room for improvement in client relationship management.', 'Increase sales by 20% this quarter', 2),
(4, '2023-02-10', 4.0, 'Creative marketing campaigns with good results. Strong analytical skills.', 'Launch new social media strategy', 2),
(5, '2023-02-15', 4.3, 'Accurate financial analysis and reporting. Good attention to detail.', 'Implement automated reporting system', 2),
(6, '2023-03-01', 4.1, 'Solid development work on frontend projects. Good team collaboration.', 'Learn new frontend framework', 1),
(7, '2023-03-05', 4.4, 'Effective operations management. Good process improvement initiatives.', 'Reduce operational costs by 15%', 2),
(8, '2023-03-10', 3.9, 'Good content creation skills. Consistent quality output.', 'Develop video content strategy', 4),
(9, '2023-03-15', 4.0, 'Strong sales performance. Good client acquisition skills.', 'Exceed quarterly targets by 25%', 3),
(10, '2023-03-20', 3.7, 'Good HR support. Room for improvement in policy development.', 'Lead recruitment for new positions', 2)
ON CONFLICT DO NOTHING;

-- Create a view for employee summary
CREATE OR REPLACE VIEW employee_summary AS
SELECT 
    e.id,
    e.employee_id,
    e.first_name,
    e.last_name,
    e.email,
    e.position,
    e.salary,
    e.hire_date,
    d.name as department_name,
    m.first_name || ' ' || m.last_name as manager_name,
    e.location,
    e.status,
    COUNT(ep.project_id) as active_projects,
    AVG(pr.rating) as avg_performance_rating
FROM employees e
LEFT JOIN departments d ON e.department_id = d.id
LEFT JOIN employees m ON e.manager_id = m.id
LEFT JOIN employee_projects ep ON e.id = ep.employee_id 
    AND ep.end_date IS NULL OR ep.end_date > CURRENT_DATE
LEFT JOIN performance_reviews pr ON e.id = pr.employee_id
    AND pr.review_date >= CURRENT_DATE - INTERVAL '1 year'
GROUP BY e.id, e.employee_id, e.first_name, e.last_name, e.email, 
         e.position, e.salary, e.hire_date, d.name, m.first_name, 
         m.last_name, e.location, e.status;

-- Create a function to get department statistics
CREATE OR REPLACE FUNCTION get_department_stats(dept_id INTEGER)
RETURNS TABLE (
    total_employees BIGINT,
    avg_salary NUMERIC,
    total_projects BIGINT,
    avg_performance_rating NUMERIC
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        COUNT(e.id) as total_employees,
        AVG(e.salary) as avg_salary,
        COUNT(p.id) as total_projects,
        AVG(pr.rating) as avg_performance_rating
    FROM departments d
    LEFT JOIN employees e ON d.id = e.department_id AND e.status = 'active'
    LEFT JOIN projects p ON d.id = p.department_id AND p.status = 'active'
    LEFT JOIN performance_reviews pr ON e.id = pr.employee_id 
        AND pr.review_date >= CURRENT_DATE - INTERVAL '1 year'
    WHERE d.id = dept_id
    GROUP BY d.id;
END;
$$ LANGUAGE plpgsql;

-- Grant permissions
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO postgres;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO postgres;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO postgres;

-- Create a sample query for testing
COMMENT ON TABLE employees IS 'Employee information and basic details';
COMMENT ON TABLE departments IS 'Department information and management structure';
COMMENT ON TABLE projects IS 'Project details and assignments';
COMMENT ON TABLE employee_projects IS 'Many-to-many relationship between employees and projects';
COMMENT ON TABLE performance_reviews IS 'Employee performance review records';

-- Final message
DO $$
BEGIN
    RAISE NOTICE 'Database initialization completed successfully!';
    RAISE NOTICE 'Sample data has been inserted for testing.';
    RAISE NOTICE 'You can now use the NLP Query Engine to query this data.';
END $$;
