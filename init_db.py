#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Скрипт инициализации базы данных PostgreSQL
Создание БД и пользователя для системы управления компаниями
"""

import psycopg2
from psycopg2 import sql
import sys

def create_database():
    """Создание базы данных и пользователя"""
    
    try:
        # Подключаемся к стандартной БД postgres для создания новой БД
        conn = psycopg2.connect(
            dbname='postgres',
            user='postgres',
            password='password',  # Стандартный пароль postgres
            host='localhost',
            port=5432
        )
        
        conn.autocommit = True
        cursor = conn.cursor()
        
        print("Подключено к PostgreSQL сервису")
        print("-" * 60)
        
        # Проверяем существование БД
        cursor.execute("""
            SELECT 1 FROM pg_database WHERE datname = 'company_db'
        """)
        
        db_exists = cursor.fetchone()
        
        if not db_exists:
            print("Создание базы данных 'company_db'...")
            cursor.execute("CREATE DATABASE company_db;")
            print("✓ База данных создана")
        else:
            print("✓ База данных 'company_db' уже существует")
        
        # Проверяем существование пользователя
        cursor.execute("""
            SELECT 1 FROM pg_user WHERE usename = 'company_user'
        """)
        
        user_exists = cursor.fetchone()
        
        if not user_exists:
            print("Создание пользователя 'company_user'...")
            cursor.execute("""
                CREATE USER company_user WITH PASSWORD 'company_password';
            """)
            print("✓ Пользователь создан")
        else:
            print("✓ Пользователь 'company_user' уже существует")
        
        # Предоставляем привилегии
        print("Выдача привилегий пользователю...")
        cursor.execute("ALTER ROLE company_user CREATEDB;")
        cursor.execute("GRANT ALL PRIVILEGES ON DATABASE company_db TO company_user;")
        print("✓ Привилегии выданы")
        
        cursor.close()
        conn.close()
        
        print("-" * 60)
        print("✓ ИНИЦИАЛИЗАЦИЯ ЗАВЕРШЕНА УСПЕШНО!")
        print("\nДанные подключения:")
        print("  БД: company_db")
        print("  Пользователь: company_user")
        print("  Пароль: company_password")
        print("  Хост: localhost")
        print("  Порт: 5432")
        
        return True
        
    except psycopg2.Error as e:
        print(f"✗ Ошибка PostgreSQL: {e}")
        print("\nУбедитесь, что:")
        print("  1. PostgreSQL установлен и работает")
        print("  2. Вы используете правильный пароль для пользователя 'postgres'")
        print("  3. PostgreSQL доступен на localhost:5432")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("ИНИЦИАЛИЗАЦИЯ БАЗЫ ДАННЫХ КОМПАНИИ")
    print("=" * 60)
    print()
    
    create_database()
