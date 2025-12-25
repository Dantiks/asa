-- ER-ДИАГРАММА (текстовый формат)
-- 
-- companies (1)
--     |
--     | (1:N)
--     v
-- departments (1)
--     |
--     | (1:N)
--     v
-- employees (1)
--     |
--     | (1:N)
--     v
-- salaries

-- Удаление таблиц если существуют (для пересоздания)
DROP TABLE IF EXISTS salaries CASCADE;
DROP TABLE IF EXISTS employees CASCADE;
DROP TABLE IF EXISTS departments CASCADE;
DROP TABLE IF EXISTS companies CASCADE;

-- ========================================
-- 1. ТАБЛИЦА КОМПАНИЙ
-- ========================================
CREATE TABLE companies (
    company_id SERIAL PRIMARY KEY,
    company_name VARCHAR(255) NOT NULL UNIQUE,
    industry VARCHAR(100) NOT NULL,
    founded_year INTEGER NOT NULL CHECK (founded_year >= 1800 AND founded_year <= EXTRACT(YEAR FROM CURRENT_DATE)),
    headquarters VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ========================================
-- 2. ТАБЛИЦА ОТДЕЛОВ
-- ========================================
CREATE TABLE departments (
    department_id SERIAL PRIMARY KEY,
    company_id INTEGER NOT NULL,
    department_name VARCHAR(255) NOT NULL,
    budget DECIMAL(12, 2) DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (company_id) REFERENCES companies(company_id) ON DELETE CASCADE,
    UNIQUE(company_id, department_name)
);

-- ========================================
-- 3. ТАБЛИЦА СОТРУДНИКОВ
-- ========================================
CREATE TABLE employees (
    employee_id SERIAL PRIMARY KEY,
    department_id INTEGER NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(20),
    position VARCHAR(100) NOT NULL,
    hire_date DATE NOT NULL,
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'on_leave')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (department_id) REFERENCES departments(department_id) ON DELETE CASCADE
);

-- ========================================
-- 4. ТАБЛИЦА ЗАРПЛАТ
-- ========================================
CREATE TABLE salaries (
    salary_id SERIAL PRIMARY KEY,
    employee_id INTEGER NOT NULL,
    amount DECIMAL(10, 2) NOT NULL CHECK (amount > 0),
    currency VARCHAR(3) DEFAULT 'USD',
    start_date DATE NOT NULL,
    end_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id) ON DELETE CASCADE
);

-- ========================================
-- ИНДЕКСЫ ДЛЯ ОПТИМИЗАЦИИ
-- ========================================
CREATE INDEX idx_employees_department ON employees(department_id);
CREATE INDEX idx_employees_email ON employees(email);
CREATE INDEX idx_salaries_employee ON salaries(employee_id);
CREATE INDEX idx_departments_company ON departments(company_id);

-- ========================================
-- ОПИСАНИЕ СТРУКТУРЫ
-- ========================================
-- 
-- COMPANIES
--   - company_id (PK): уникальный ID компании
--   - company_name: название компании (уникальное)
--   - industry: вид деятельности
--   - founded_year: год основания
--   - headquarters: место расположения
--   - created_at: дата создания записи
--
-- DEPARTMENTS
--   - department_id (PK): уникальный ID отдела
--   - company_id (FK): ссылка на компанию (связь 1:N)
--   - department_name: название отдела
--   - budget: бюджет отдела
--   - created_at: дата создания записи
--
-- EMPLOYEES
--   - employee_id (PK): уникальный ID сотрудника
--   - department_id (FK): ссылка на отдел (связь 1:N)
--   - first_name, last_name: имя и фамилия
--   - email: электронная почта (уникальная)
--   - phone: номер телефона
--   - position: должность
--   - hire_date: дата найма
--   - status: статус (active/inactive/on_leave)
--   - created_at: дата создания записи
--
-- SALARIES
--   - salary_id (PK): уникальный ID зарплаты
--   - employee_id (FK): ссылка на сотрудника (связь 1:N)
--   - amount: размер зарплаты
--   - currency: валюта
--   - start_date: дата начала
--   - end_date: дата окончания (NULL если текущая)
--   - created_at: дата создания записи
