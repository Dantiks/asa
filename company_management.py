#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Система управления компаниями и сотрудниками
Демонстрация работы с PostgreSQL через Python
"""

import psycopg2
from psycopg2 import sql
from datetime import date, datetime, timedelta
import sys

class CompanyManagementSystem:
    """Класс для управления базой данных компаний и сотрудников"""
    
    def __init__(self, dbname, user, password, host='localhost', port=5432):
        """Инициализация подключения к БД"""
        self.dbname = dbname
        self.user = user
        self.password = password
        self.host = host
        self.port = port
        self.conn = None
        self.cursor = None
    
    def connect(self):
        """Подключение к базе данных"""
        try:
            self.conn = psycopg2.connect(
                dbname=self.dbname,
                user=self.user,
                password=self.password,
                host=self.host,
                port=self.port
            )
            self.cursor = self.conn.cursor()
            print("✓ Успешное подключение к PostgreSQL!")
            print(f"  База данных: {self.dbname}")
            print(f"  Хост: {self.host}")
            return True
        except psycopg2.Error as e:
            print(f"✗ Ошибка подключения: {e}")
            return False
    
    def disconnect(self):
        """Отключение от БД"""
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
        print("✓ Отключение от БД выполнено")
    
    def execute_query(self, query, params=None):
        """Выполнение SQL запроса"""
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            self.conn.commit()
            return True
        except psycopg2.Error as e:
            self.conn.rollback()
            print(f"✗ Ошибка SQL: {e}")
            return False
    
    def fetch_query(self, query, params=None):
        """Выполнение SELECT запроса с возвращением результатов"""
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            return self.cursor.fetchall()
        except psycopg2.Error as e:
            print(f"✗ Ошибка SQL: {e}")
            return []
    
    def fetch_one(self, query, params=None):
        """Получение одной строки"""
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            return self.cursor.fetchone()
        except psycopg2.Error as e:
            print(f"✗ Ошибка SQL: {e}")
            return None
    
    # ============================================
    # CREATE ОПЕРАЦИИ
    # ============================================
    
    def create_tables(self):
        """CREATE: Создание всех таблиц"""
        print("\n" + "="*60)
        print("1. CREATE - СОЗДАНИЕ ТАБЛИЦ")
        print("="*60)
        
        queries = [
            # Удаление старых таблиц
            "DROP TABLE IF EXISTS salaries CASCADE;",
            "DROP TABLE IF EXISTS employees CASCADE;",
            "DROP TABLE IF EXISTS departments CASCADE;",
            "DROP TABLE IF EXISTS companies CASCADE;",
            
            # Таблица компаний
            """CREATE TABLE companies (
                company_id SERIAL PRIMARY KEY,
                company_name VARCHAR(255) NOT NULL UNIQUE,
                industry VARCHAR(100) NOT NULL,
                founded_year INTEGER NOT NULL CHECK (founded_year >= 1800),
                headquarters VARCHAR(255),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );""",
            
            # Таблица отделов
            """CREATE TABLE departments (
                department_id SERIAL PRIMARY KEY,
                company_id INTEGER NOT NULL,
                department_name VARCHAR(255) NOT NULL,
                budget DECIMAL(12, 2) DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (company_id) REFERENCES companies(company_id) ON DELETE CASCADE,
                UNIQUE(company_id, department_name)
            );""",
            
            # Таблица сотрудников
            """CREATE TABLE employees (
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
            );""",
            
            # Таблица зарплат
            """CREATE TABLE salaries (
                salary_id SERIAL PRIMARY KEY,
                employee_id INTEGER NOT NULL,
                amount DECIMAL(10, 2) NOT NULL CHECK (amount > 0),
                currency VARCHAR(3) DEFAULT 'USD',
                start_date DATE NOT NULL,
                end_date DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (employee_id) REFERENCES employees(employee_id) ON DELETE CASCADE
            );""",
            
            # Индексы
            "CREATE INDEX idx_employees_department ON employees(department_id);",
            "CREATE INDEX idx_employees_email ON employees(email);",
            "CREATE INDEX idx_salaries_employee ON salaries(employee_id);",
            "CREATE INDEX idx_departments_company ON departments(company_id);"
        ]
        
        for query in queries:
            if self.execute_query(query):
                print(f"✓ Выполнено: {query[:60]}...")
        
        print("\n✓ ВСЕ ТАБЛИЦЫ СОЗДАНЫ УСПЕШНО!")
    
    # ============================================
    # INSERT ОПЕРАЦИИ
    # ============================================
    
    def insert_companies(self):
        """INSERT: Вставка компаний"""
        print("\n" + "="*60)
        print("2. INSERT - ВСТАВКА ДАННЫХ")
        print("="*60)
        print("\n2.1 Вставка компаний:")
        
        companies = [
            ("TechCorp International", "Information Technology", 2010, "San Francisco, USA"),
            ("GlobalBankPro", "Financial Services", 1995, "New York, USA"),
            ("EcoSolutions Ltd", "Environmental Services", 2015, "London, UK"),
            ("MediCare Group", "Healthcare", 2005, "Berlin, Germany")
        ]
        
        query = """
            INSERT INTO companies (company_name, industry, founded_year, headquarters)
            VALUES (%s, %s, %s, %s)
            RETURNING company_id, company_name
        """
        
        for company in companies:
            result = self.fetch_one(query, company)
            if result:
                print(f"  ✓ Компания #{result[0]}: {result[1]}")
                self.conn.commit()
    
    def insert_departments(self):
        """INSERT: Вставка отделов"""
        print("\n2.2 Вставка отделов:")
        
        # Сначала получим ID компаний
        companies = self.fetch_query("SELECT company_id, company_name FROM companies;")
        
        if not companies:
            print("  ✗ Нет компаний в БД!")
            return
        
        departments = [
            (companies[0][0], "Software Development", 500000.00),
            (companies[0][0], "Quality Assurance", 300000.00),
            (companies[0][0], "DevOps", 350000.00),
            (companies[1][0], "Investment Banking", 1000000.00),
            (companies[1][0], "Risk Management", 600000.00),
            (companies[2][0], "Research", 400000.00),
            (companies[2][0], "Operations", 250000.00),
            (companies[3][0], "Clinical", 800000.00),
            (companies[3][0], "Administration", 350000.00),
        ]
        
        query = """
            INSERT INTO departments (company_id, department_name, budget)
            VALUES (%s, %s, %s)
            RETURNING department_id, department_name
        """
        
        for dept in departments:
            result = self.fetch_one(query, dept)
            if result:
                print(f"  ✓ Отдел #{result[0]}: {result[1]}")
                self.conn.commit()
    
    def insert_employees(self):
        """INSERT: Вставка сотрудников"""
        print("\n2.3 Вставка сотрудников:")
        
        # Получим ID отделов
        departments = self.fetch_query("SELECT department_id FROM departments ORDER BY department_id;")
        
        if not departments:
            print("  ✗ Нет отделов в БД!")
            return
        
        employees_data = [
            (departments[0][0], "Иван", "Петров", "ivan.petrov@techcorp.com", "+7-9001234567", "Senior Developer", date(2015, 3, 15)),
            (departments[0][0], "Мария", "Сидорова", "maria.sidorova@techcorp.com", "+7-9001234568", "Developer", date(2018, 6, 1)),
            (departments[0][0], "Алексей", "Иванов", "alex.ivanov@techcorp.com", "+7-9001234569", "Junior Developer", date(2022, 1, 10)),
            (departments[1][0], "Елена", "Козлова", "elena.kozlova@techcorp.com", "+7-9001234570", "QA Engineer", date(2019, 4, 20)),
            (departments[1][0], "Дмитрий", "Соколов", "dmitry.sokolov@techcorp.com", "+7-9001234571", "QA Lead", date(2017, 9, 5)),
            (departments[2][0], "Николай", "Морозов", "nikolai.morozov@techcorp.com", "+7-9001234572", "DevOps Engineer", date(2020, 2, 1)),
            (departments[3][0], "James", "Smith", "james.smith@globalbank.com", "+1-2125551234", "Investment Manager", date(2016, 8, 15)),
            (departments[3][0], "Sarah", "Johnson", "sarah.johnson@globalbank.com", "+1-2125551235", "Senior Analyst", date(2014, 5, 20)),
            (departments[4][0], "Michael", "Williams", "michael.williams@globalbank.com", "+1-2125551236", "Risk Officer", date(2018, 11, 1)),
            (departments[5][0], "Emma", "Brown", "emma.brown@ecosolutions.com", "+44-2071234567", "Research Scientist", date(2017, 7, 10)),
            (departments[6][0], "Oliver", "Davis", "oliver.davis@ecosolutions.com", "+44-2071234568", "Operations Manager", date(2019, 3, 15)),
            (departments[7][0], "Anna", "Schmidt", "anna.schmidt@medicare.de", "+49-3012345678", "Doctor", date(2012, 1, 1)),
            (departments[7][0], "Hans", "Mueller", "hans.mueller@medicare.de", "+49-3012345679", "Nurse", date(2018, 6, 15)),
            (departments[8][0], "Petra", "Weber", "petra.weber@medicare.de", "+49-3012345680", "Administrator", date(2020, 9, 1)),
        ]
        
        query = """
            INSERT INTO employees (department_id, first_name, last_name, email, phone, position, hire_date)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING employee_id, first_name, last_name
        """
        
        for emp in employees_data:
            result = self.fetch_one(query, emp)
            if result:
                print(f"  ✓ Сотрудник #{result[0]}: {result[1]} {result[2]}")
                self.conn.commit()
    
    def insert_salaries(self):
        """INSERT: Вставка зарплат"""
        print("\n2.4 Вставка зарплат:")
        
        # Получим ID сотрудников
        employees = self.fetch_query("SELECT employee_id FROM employees ORDER BY employee_id;")
        
        if not employees:
            print("  ✗ Нет сотрудников в БД!")
            return
        
        salaries_data = [
            (employees[0][0], 150000.00, "RUB", date(2015, 3, 15), None),
            (employees[1][0], 100000.00, "RUB", date(2018, 6, 1), None),
            (employees[2][0], 60000.00, "RUB", date(2022, 1, 10), None),
            (employees[3][0], 90000.00, "RUB", date(2019, 4, 20), None),
            (employees[4][0], 120000.00, "RUB", date(2017, 9, 5), None),
            (employees[5][0], 130000.00, "RUB", date(2020, 2, 1), None),
            (employees[6][0], 180000.00, "USD", date(2016, 8, 15), None),
            (employees[7][0], 160000.00, "USD", date(2014, 5, 20), None),
            (employees[8][0], 140000.00, "USD", date(2018, 11, 1), None),
            (employees[9][0], 75000.00, "GBP", date(2017, 7, 10), None),
            (employees[10][0], 85000.00, "GBP", date(2019, 3, 15), None),
            (employees[11][0], 95000.00, "EUR", date(2012, 1, 1), None),
            (employees[12][0], 65000.00, "EUR", date(2018, 6, 15), None),
            (employees[13][0], 55000.00, "EUR", date(2020, 9, 1), None),
        ]
        
        query = """
            INSERT INTO salaries (employee_id, amount, currency, start_date, end_date)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING salary_id
        """
        
        for sal in salaries_data:
            result = self.fetch_one(query, sal)
            if result:
                print(f"  ✓ Запись зарплаты #{result[0]}: {sal[1]} {sal[2]}")
                self.conn.commit()
        
        print("\n✓ ВСТАВКА ДАННЫХ ЗАВЕРШЕНА!")
    
    # ============================================
    # SELECT ОПЕРАЦИИ
    # ============================================
    
    def select_all_companies(self):
        """SELECT: Получение всех компаний"""
        print("\n" + "="*60)
        print("3. SELECT - ПОЛУЧЕНИЕ ДАННЫХ")
        print("="*60)
        print("\n3.1 ВСЕ КОМПАНИИ:")
        
        query = """
            SELECT company_id, company_name, industry, founded_year, headquarters
            FROM companies
            ORDER BY company_id;
        """
        
        results = self.fetch_query(query)
        if results:
            for row in results:
                print(f"  ID:{row[0]} | {row[1]} | {row[2]} | Основана: {row[3]} | {row[4]}")
        else:
            print("  Нет данных")
    
    def select_departments_with_company(self):
        """SELECT: Отделы с информацией о компании"""
        print("\n3.2 ОТДЕЛЫ С ИНФОРМАЦИЕЙ О КОМПАНИЯХ:")
        
        query = """
            SELECT d.department_id, c.company_name, d.department_name, d.budget
            FROM departments d
            JOIN companies c ON d.company_id = c.company_id
            ORDER BY c.company_name, d.department_name;
        """
        
        results = self.fetch_query(query)
        if results:
            for row in results:
                print(f"  Отдел #{row[0]} | {row[1]} > {row[2]} | Бюджет: {row[3]}")
        else:
            print("  Нет данных")
    
    def select_employees_detailed(self):
        """SELECT: Детальная информация о сотрудниках"""
        print("\n3.3 СОТРУДНИКИ С ПОЛНОЙ ИНФОРМАЦИЕЙ:")
        
        query = """
            SELECT e.employee_id, e.first_name, e.last_name, e.position, 
                   d.department_name, c.company_name, e.hire_date, e.status
            FROM employees e
            JOIN departments d ON e.department_id = d.department_id
            JOIN companies c ON d.company_id = c.company_id
            ORDER BY c.company_name, d.department_name, e.last_name;
        """
        
        results = self.fetch_query(query)
        if results:
            print(f"  {'ID':<4} {'Имя':<20} {'Должность':<20} {'Отдел':<20} {'Компания':<20} {'Статус':<10}")
            print("  " + "-"*114)
            for row in results:
                print(f"  {row[0]:<4} {row[1] + ' ' + row[2]:<20} {row[3]:<20} {row[4]:<20} {row[5]:<20} {row[7]:<10}")
        else:
            print("  Нет данных")
    
    def select_employees_with_salary(self):
        """SELECT: Сотрудники с зарплатой"""
        print("\n3.4 СОТРУДНИКИ И ИХ ТЕКУЩАЯ ЗАРПЛАТА:")
        
        query = """
            SELECT e.employee_id, e.first_name, e.last_name, s.amount, s.currency
            FROM employees e
            LEFT JOIN salaries s ON e.employee_id = s.employee_id AND s.end_date IS NULL
            ORDER BY e.employee_id;
        """
        
        results = self.fetch_query(query)
        if results:
            print(f"  {'ID':<4} {'ФИО':<30} {'Зарплата':<15} {'Валюта':<8}")
            print("  " + "-"*60)
            for row in results:
                name = f"{row[1]} {row[2]}"
                salary = f"{row[3]}" if row[3] else "Не указана"
                currency = row[4] if row[4] else "-"
                print(f"  {row[0]:<4} {name:<30} {salary:<15} {currency:<8}")
        else:
            print("  Нет данных")
    
    def select_employees_by_department(self, department_name):
        """SELECT: Сотрудники по названию отдела"""
        print(f"\n3.5 СОТРУДНИКИ ОТДЕЛА '{department_name}':")
        
        query = """
            SELECT e.employee_id, e.first_name, e.last_name, e.position, e.hire_date
            FROM employees e
            JOIN departments d ON e.department_id = d.department_id
            WHERE d.department_name = %s
            ORDER BY e.hire_date;
        """
        
        results = self.fetch_query(query, (department_name,))
        if results:
            for row in results:
                print(f"  ID:{row[0]} | {row[1]} {row[2]} | {row[3]} | Дата найма: {row[4]}")
        else:
            print(f"  Отдел '{department_name}' не найден или в нём нет сотрудников")
    
    # ============================================
    # UPDATE ОПЕРАЦИИ
    # ============================================
    
    def update_employee_status(self, employee_id, new_status):
        """UPDATE: Обновление статуса сотрудника"""
        print("\n" + "="*60)
        print("4. UPDATE - ОБНОВЛЕНИЕ ДАННЫХ")
        print("="*60)
        print(f"\n4.1 Обновление статуса сотрудника #{employee_id} на '{new_status}':")
        
        # Проверяем текущий статус
        select_query = "SELECT first_name, last_name, status FROM employees WHERE employee_id = %s;"
        old_data = self.fetch_one(select_query, (employee_id,))
        
        if old_data:
            print(f"  Было: {old_data[0]} {old_data[1]} - статус '{old_data[2]}'")
            
            update_query = """
                UPDATE employees
                SET status = %s
                WHERE employee_id = %s;
            """
            
            if self.execute_query(update_query, (new_status, employee_id)):
                new_data = self.fetch_one(select_query, (employee_id,))
                print(f"  Стало: {new_data[0]} {new_data[1]} - статус '{new_data[2]}'")
                print(f"  ✓ Статус обновлён!")
        else:
            print(f"  ✗ Сотрудник #{employee_id} не найден")
    
    def update_employee_salary(self, employee_id, new_amount, currency="USD"):
        """UPDATE: Обновление зарплаты сотрудника"""
        print(f"\n4.2 Обновление зарплаты сотрудника #{employee_id}:")
        
        # Получаем информацию о сотруднике
        emp_query = "SELECT first_name, last_name FROM employees WHERE employee_id = %s;"
        emp = self.fetch_one(emp_query, (employee_id,))
        
        if not emp:
            print(f"  ✗ Сотрудник #{employee_id} не найден")
            return
        
        # Получаем текущую зарплату
        sal_query = """
            SELECT salary_id, amount, currency FROM salaries 
            WHERE employee_id = %s AND end_date IS NULL;
        """
        old_salary = self.fetch_one(sal_query, (employee_id,))
        
        if old_salary:
            print(f"  Сотрудник: {emp[0]} {emp[1]}")
            print(f"  Была: {old_salary[1]} {old_salary[2]}")
            
            # Закрываем старую зарплату
            update_query = "UPDATE salaries SET end_date = %s WHERE salary_id = %s;"
            self.execute_query(update_query, (date.today(), old_salary[0]))
        
        # Добавляем новую зарплату
        insert_query = """
            INSERT INTO salaries (employee_id, amount, currency, start_date)
            VALUES (%s, %s, %s, %s)
            RETURNING salary_id;
        """
        result = self.fetch_one(insert_query, (employee_id, new_amount, currency, date.today()))
        if result:
            print(f"  Стала: {new_amount} {currency}")
            print(f"  ✓ Зарплата обновлена!")
            self.conn.commit()
    
    def update_department_budget(self, department_id, new_budget):
        """UPDATE: Обновление бюджета отдела"""
        print(f"\n4.3 Обновление бюджета отдела #{department_id}:")
        
        # Получаем текущий бюджет
        select_query = "SELECT department_name, budget FROM departments WHERE department_id = %s;"
        old_data = self.fetch_one(select_query, (department_id,))
        
        if old_data:
            print(f"  Отдел: {old_data[0]}")
            print(f"  Был бюджет: {old_data[1]}")
            
            update_query = """
                UPDATE departments
                SET budget = %s
                WHERE department_id = %s;
            """
            
            if self.execute_query(update_query, (new_budget, department_id)):
                new_data = self.fetch_one(select_query, (department_id,))
                print(f"  Новый бюджет: {new_data[1]}")
                print(f"  ✓ Бюджет обновлён!")
        else:
            print(f"  ✗ Отдел #{department_id} не найден")
    
    # ============================================
    # DELETE ОПЕРАЦИИ
    # ============================================
    
    def delete_employee(self, employee_id):
        """DELETE: Удаление сотрудника"""
        print("\n" + "="*60)
        print("5. DELETE - УДАЛЕНИЕ ДАННЫХ")
        print("="*60)
        print(f"\n5.1 Удаление сотрудника #{employee_id}:")
        
        # Получаем информацию о сотруднике перед удалением
        select_query = """
            SELECT first_name, last_name, email 
            FROM employees 
            WHERE employee_id = %s;
        """
        emp = self.fetch_one(select_query, (employee_id,))
        
        if emp:
            print(f"  Удаляется: {emp[0]} {emp[1]} ({emp[2]})")
            
            delete_query = "DELETE FROM employees WHERE employee_id = %s;"
            
            if self.execute_query(delete_query, (employee_id,)):
                print(f"  ✓ Сотрудник удалён!")
                print(f"  Примечание: История зарплаты (salaries) удалена каскадно")
        else:
            print(f"  ✗ Сотрудник #{employee_id} не найден")
    
    def delete_department(self, department_id):
        """DELETE: Удаление отдела"""
        print(f"\n5.2 Удаление отдела #{department_id}:")
        
        # Получаем информацию об отделе
        select_query = """
            SELECT department_name, 
                   (SELECT COUNT(*) FROM employees WHERE department_id = %s) as emp_count
            FROM departments 
            WHERE department_id = %s;
        """
        dept = self.fetch_one(select_query, (department_id, department_id))
        
        if dept:
            print(f"  Удаляется отдел: {dept[0]}")
            print(f"  В отделе сотрудников: {dept[1]}")
            
            delete_query = "DELETE FROM departments WHERE department_id = %s;"
            
            if self.execute_query(delete_query, (department_id,)):
                print(f"  ✓ Отдел удалён!")
                print(f"  Примечание: Все сотрудники отдела удалены каскадно")
        else:
            print(f"  ✗ Отдел #{department_id} не найден")
    
    def delete_salary_history(self, employee_id, salary_id):
        """DELETE: Удаление записи зарплаты"""
        print(f"\n5.3 Удаление записи зарплаты #{salary_id} для сотрудника #{employee_id}:")
        
        # Получаем информацию о зарплате
        select_query = """
            SELECT e.first_name, e.last_name, s.amount, s.currency, s.start_date, s.end_date
            FROM salaries s
            JOIN employees e ON s.employee_id = e.employee_id
            WHERE s.salary_id = %s AND s.employee_id = %s;
        """
        sal = self.fetch_one(select_query, (salary_id, employee_id))
        
        if sal:
            print(f"  Сотрудник: {sal[0]} {sal[1]}")
            print(f"  Зарплата: {sal[2]} {sal[3]} (с {sal[4]} по {sal[5] if sal[5] else 'настоящее время'})")
            
            delete_query = "DELETE FROM salaries WHERE salary_id = %s;"
            
            if self.execute_query(delete_query, (salary_id,)):
                print(f"  ✓ Запись зарплаты удалена!")
        else:
            print(f"  ✗ Запись зарплаты не найдена")
    
    # ============================================
    # ВСПОМОГАТЕЛЬНЫЕ ОПЕРАЦИИ
    # ============================================
    
    def print_database_statistics(self):
        """Вывести статистику БД"""
        print("\n" + "="*60)
        print("СТАТИСТИКА БД")
        print("="*60)
        
        queries = [
            ("Компаний", "SELECT COUNT(*) FROM companies;"),
            ("Отделов", "SELECT COUNT(*) FROM departments;"),
            ("Сотрудников", "SELECT COUNT(*) FROM employees;"),
            ("Записей зарплаты", "SELECT COUNT(*) FROM salaries;"),
        ]
        
        for label, query in queries:
            result = self.fetch_one(query)
            if result:
                print(f"  {label}: {result[0]}")
    
    def run_full_demo(self):
        """Запустить полную демонстрацию всех операций"""
        print("\n" + "="*80)
        print(" "*15 + "ДЕМОНСТРАЦИЯ СИСТЕМЫ УПРАВЛЕНИЯ КОМПАНИЯМИ И СОТРУДНИКАМИ")
        print("="*80)
        
        if not self.connect():
            return
        
        try:
            # CREATE
            self.create_tables()
            
            # INSERT
            self.insert_companies()
            self.insert_departments()
            self.insert_employees()
            self.insert_salaries()
            
            # SELECT
            self.select_all_companies()
            self.select_departments_with_company()
            self.select_employees_detailed()
            self.select_employees_with_salary()
            self.select_employees_by_department("Software Development")
            self.select_employees_by_department("Clinical")
            
            # UPDATE
            self.update_employee_status(1, "on_leave")
            self.update_employee_salary(2, 115000, "RUB")
            self.update_department_budget(1, 600000.00)
            
            # DELETE
            self.delete_employee(14)
            self.delete_department(9)
            
            # Статистика после изменений
            self.print_database_statistics()
            
            print("\n" + "="*80)
            print("✓ ДЕМОНСТРАЦИЯ ЗАВЕРШЕНА УСПЕШНО!")
            print("="*80 + "\n")
            
        finally:
            self.disconnect()


def main():
    """Главная функция"""
    
    # Настройки подключения
    DB_NAME = "company_db"
    DB_USER = "postgres"
    DB_PASSWORD = "password"  # Измените на вашу пароль
    DB_HOST = "localhost"
    DB_PORT = 5432
    
    # Создание системы и запуск демонстрации
    system = CompanyManagementSystem(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT
    )
    
    system.run_full_demo()


if __name__ == "__main__":
    main()
