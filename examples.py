#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Примеры использования системы управления компаниями и сотрудниками
Демонстрация различных способов работы с БД
"""

from company_management import CompanyManagementSystem
import sys

def example_1_basic_operations():
    """Пример 1: Базовые операции"""
    print("\n" + "="*80)
    print("ПРИМЕР 1: БАЗОВЫЕ ОПЕРАЦИИ (CREATE, INSERT, SELECT)")
    print("="*80)
    
    system = CompanyManagementSystem(
        dbname="company_db",
        user="postgres",
        password="password",
        host="localhost"
    )
    
    if system.connect():
        print("\n✓ Подключено к БД")
        
        # CREATE
        print("\n1. Создание таблиц...")
        system.create_tables()
        
        # INSERT
        print("\n2. Вставка данных...")
        system.insert_companies()
        system.insert_departments()
        system.insert_employees()
        system.insert_salaries()
        
        # SELECT
        print("\n3. Получение данных...")
        system.select_all_companies()
        system.select_employees_detailed()
        
        system.disconnect()

def example_2_update_operations():
    """Пример 2: Операции обновления"""
    print("\n" + "="*80)
    print("ПРИМЕР 2: ОПЕРАЦИИ ОБНОВЛЕНИЯ (UPDATE)")
    print("="*80)
    
    system = CompanyManagementSystem(
        dbname="company_db",
        user="postgres",
        password="password",
        host="localhost"
    )
    
    if system.connect():
        print("\n✓ Подключено к БД")
        
        # UPDATE примеры
        system.update_employee_status(3, "on_leave")
        system.update_employee_salary(5, 125000, "RUB")
        system.update_department_budget(2, 350000)
        
        # SELECT для проверки
        print("\nПроверка обновлений:")
        system.select_employees_detailed()
        system.select_employees_with_salary()
        
        system.disconnect()

def example_3_delete_operations():
    """Пример 3: Операции удаления"""
    print("\n" + "="*80)
    print("ПРИМЕР 3: ОПЕРАЦИИ УДАЛЕНИЯ (DELETE)")
    print("="*80)
    
    system = CompanyManagementSystem(
        dbname="company_db",
        user="postgres",
        password="password",
        host="localhost"
    )
    
    if system.connect():
        print("\n✓ Подключено к БД")
        
        # DELETE примеры
        system.delete_employee(13)
        system.delete_department(8)
        
        # Статистика
        print("\nОставшиеся данные:")
        system.print_database_statistics()
        
        system.disconnect()

def example_4_complex_queries():
    """Пример 4: Сложные запросы"""
    print("\n" + "="*80)
    print("ПРИМЕР 4: СЛОЖНЫЕ ЗАПРОСЫ (JOIN, AGGREGATION)")
    print("="*80)
    
    system = CompanyManagementSystem(
        dbname="company_db",
        user="postgres",
        password="password",
        host="localhost"
    )
    
    if system.connect():
        print("\n✓ Подключено к БД")
        
        # Сложный запрос 1: Средняя зарплата по отделам
        print("\n1. СРЕДНЯЯ ЗАРПЛАТА ПО ОТДЕЛАМ:")
        query1 = """
            SELECT d.department_name, COUNT(e.employee_id) as count_employees, 
                   AVG(s.amount) as avg_salary, s.currency
            FROM departments d
            LEFT JOIN employees e ON d.department_id = e.department_id
            LEFT JOIN salaries s ON e.employee_id = s.employee_id AND s.end_date IS NULL
            GROUP BY d.department_id, d.department_name, s.currency
            ORDER BY d.department_name;
        """
        results = system.fetch_query(query1)
        if results:
            print(f"  {'Отдел':<30} {'Сотрудников':<15} {'Ср. зарплата':<15} {'Валюта':<8}")
            print("  " + "-"*70)
            for row in results:
                print(f"  {row[0]:<30} {row[1]:<15} {row[2]:<15.2f} {row[3]:<8}")
        
        # Сложный запрос 2: Сотрудники по компаниям
        print("\n2. КОЛИЧЕСТВО СОТРУДНИКОВ ПО КОМПАНИЯМ:")
        query2 = """
            SELECT c.company_name, COUNT(e.employee_id) as total_employees
            FROM companies c
            LEFT JOIN departments d ON c.company_id = d.company_id
            LEFT JOIN employees e ON d.department_id = e.department_id
            GROUP BY c.company_id, c.company_name
            ORDER BY total_employees DESC;
        """
        results = system.fetch_query(query2)
        if results:
            print(f"  {'Компания':<40} {'Сотрудников':<15}")
            print("  " + "-"*55)
            for row in results:
                print(f"  {row[0]:<40} {row[1]:<15}")
        
        # Сложный запрос 3: История зарплаты сотрудника
        print("\n3. ИСТОРИЯ ЗАРПЛАТЫ СОТРУДНИКА (ID=1):")
        query3 = """
            SELECT e.first_name, e.last_name, s.amount, s.currency, 
                   s.start_date, s.end_date, 
                   CASE WHEN s.end_date IS NULL THEN 'Текущая' ELSE 'Архив' END as status
            FROM employees e
            LEFT JOIN salaries s ON e.employee_id = s.employee_id
            WHERE e.employee_id = 1
            ORDER BY s.start_date DESC;
        """
        results = system.fetch_query(query3)
        if results:
            print(f"  {'ФИО':<30} {'Зарплата':<15} {'Период':<40} {'Статус':<15}")
            print("  " + "-"*100)
            for row in results:
                name = f"{row[0]} {row[1]}"
                period = f"{row[4]} → {row[5] if row[5] else 'наст. время'}"
                print(f"  {name:<30} {row[2]} {row[3]:<12} {period:<40} {row[6]:<15}")
        
        system.disconnect()

def example_5_transaction_demo():
    """Пример 5: Демонстрация транзакций"""
    print("\n" + "="*80)
    print("ПРИМЕР 5: ДЕМОНСТРАЦИЯ РАБОТЫ ТРАНЗАКЦИЙ И ОТКАТОВ")
    print("="*80)
    
    system = CompanyManagementSystem(
        dbname="company_db",
        user="postgres",
        password="password",
        host="localhost"
    )
    
    if system.connect():
        print("\n✓ Подключено к БД")
        
        print("\n1. Количество сотрудников ДО операций:")
        result = system.fetch_one("SELECT COUNT(*) FROM employees;")
        if result:
            print(f"   Всего сотрудников: {result[0]}")
        
        print("\n2. Обновление статуса сотрудника...")
        system.update_employee_status(2, "inactive")
        print("   ✓ Статус обновлён (COMMIT выполнен)")
        
        print("\n3. Удаление сотрудника с ID=4...")
        system.delete_employee(4)
        print("   ✓ Сотрудник удалён (COMMIT выполнен)")
        
        print("\n4. Количество сотрудников ПОСЛЕ операций:")
        result = system.fetch_one("SELECT COUNT(*) FROM employees;")
        if result:
            print(f"   Всего сотрудников: {result[0]}")
        
        print("\n5. Полная статистика БД:")
        system.print_database_statistics()
        
        system.disconnect()

def example_6_error_handling():
    """Пример 6: Обработка ошибок"""
    print("\n" + "="*80)
    print("ПРИМЕР 6: ОБРАБОТКА ОШИБОК")
    print("="*80)
    
    system = CompanyManagementSystem(
        dbname="company_db",
        user="postgres",
        password="password",
        host="localhost"
    )
    
    if system.connect():
        print("\n✓ Подключено к БД")
        
        # Попытка вставить дублирующееся значение
        print("\n1. Попытка вставить дублирующееся имя компании...")
        query = "INSERT INTO companies (company_name, industry, founded_year) VALUES (%s, %s, %s);"
        if not system.execute_query(query, ("TechCorp International", "IT", 2010)):
            print("   ✗ Ошибка: компания с таким именем уже существует")
        
        # Попытка удалить несуществующий отдел
        print("\n2. Попытка удалить несуществующий отдел...")
        system.delete_department(999)
        print("   ✓ Операция проверена (отдел не найден)")
        
        # Попытка обновить несуществующего сотрудника
        print("\n3. Попытка обновить несуществующего сотрудника...")
        system.update_employee_status(999, "inactive")
        print("   ✓ Операция проверена (сотрудник не найден)")
        
        system.disconnect()

def example_7_filtering():
    """Пример 7: Фильтрация и поиск"""
    print("\n" + "="*80)
    print("ПРИМЕР 7: ФИЛЬТРАЦИЯ И ПОИСК ДАННЫХ")
    print("="*80)
    
    system = CompanyManagementSystem(
        dbname="company_db",
        user="postgres",
        password="password",
        host="localhost"
    )
    
    if system.connect():
        print("\n✓ Подключено к БД")
        
        # Поиск 1: Активные сотрудники
        print("\n1. АКТИВНЫЕ СОТРУДНИКИ:")
        query1 = """
            SELECT e.employee_id, e.first_name, e.last_name, e.position, e.status
            FROM employees e
            WHERE e.status = 'active'
            ORDER BY e.last_name;
        """
        results = system.fetch_query(query1)
        if results:
            print(f"  {'ID':<4} {'ФИО':<30} {'Должность':<25} {'Статус':<10}")
            print("  " + "-"*70)
            for row in results:
                name = f"{row[1]} {row[2]}"
                print(f"  {row[0]:<4} {name:<30} {row[3]:<25} {row[4]:<10}")
        
        # Поиск 2: Сотрудники по названию отдела
        print("\n2. СОТРУДНИКИ РАЗРАБОТКИ:")
        system.select_employees_by_department("Software Development")
        
        # Поиск 3: Сотрудники с высокой зарплатой
        print("\n3. СОТРУДНИКИ С ЗАРПЛАТОЙ > 100000 RUB:")
        query3 = """
            SELECT e.employee_id, e.first_name, e.last_name, e.position, s.amount
            FROM employees e
            JOIN salaries s ON e.employee_id = s.employee_id AND s.end_date IS NULL
            WHERE s.amount > 100000 AND s.currency = 'RUB'
            ORDER BY s.amount DESC;
        """
        results = system.fetch_query(query3)
        if results:
            print(f"  {'ID':<4} {'ФИО':<30} {'Должность':<20} {'Зарплата':<12}")
            print("  " + "-"*70)
            for row in results:
                name = f"{row[1]} {row[2]}"
                print(f"  {row[0]:<4} {name:<30} {row[3]:<20} {row[4]:<12}")
        
        system.disconnect()

def main():
    """Главная функция для запуска примеров"""
    
    print("\n" + "="*80)
    print(" "*15 + "ПРИМЕРЫ ИСПОЛЬЗОВАНИЯ СИСТЕМЫ УПРАВЛЕНИЯ КОМПАНИЯМИ")
    print("="*80)
    
    examples = [
        ("1", "Базовые операции (CREATE, INSERT, SELECT)", example_1_basic_operations),
        ("2", "Операции обновления (UPDATE)", example_2_update_operations),
        ("3", "Операции удаления (DELETE)", example_3_delete_operations),
        ("4", "Сложные запросы (JOIN, GROUP BY)", example_4_complex_queries),
        ("5", "Транзакции и откаты", example_5_transaction_demo),
        ("6", "Обработка ошибок", example_6_error_handling),
        ("7", "Фильтрация и поиск", example_7_filtering),
        ("0", "Запустить все примеры", None),
    ]
    
    print("\nДоступные примеры:")
    for code, name, _ in examples:
        print(f"  {code}. {name}")
    print("\nВводит 'q' для выхода")
    
    while True:
        choice = input("\nВыберите пример (0-7 или q): ").strip().lower()
        
        if choice == 'q':
            print("До свидания!")
            break
        
        if choice == '0':
            # Запустить все примеры
            for code, _, func in examples[:-1]:  # Исключаем "запустить все"
                try:
                    func()
                except Exception as e:
                    print(f"\n✗ Ошибка при выполнении примера: {e}")
        elif choice in ['1', '2', '3', '4', '5', '6', '7']:
            func = examples[int(choice) - 1][2]
            try:
                func()
            except Exception as e:
                print(f"\n✗ Ошибка: {e}")
                print("Убедитесь, что:")
                print("  1. PostgreSQL запущен")
                print("  2. База данных 'company_db' создана")
                print("  3. Правильно установлены учётные данные подключения")
        else:
            print("✗ Неверный выбор. Попробуйте снова.")

if __name__ == "__main__":
    main()
