"""
Демонстрация защиты от SQL-инъекций.
Показывает, что SQLAlchemy параметризирует запросы.
"""
import sqlite3
import requests
import json
import urllib3


urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BASE_URL = "http://localhost"


def test_sql_injection():
    """Демонстрирует защиту от SQL-инъекций"""
    print("="*70)
    print("ТЕСТ ЗАЩИТЫ ОТ SQL-ИНЪЕКЦИЙ")
    print("="*70)
    
    # 1. Прямой SQL-запрос (уязвимый)
    print("\n1. ПРЯМОЙ SQL-ЗАПРОС (уязвимый):")
    print("-"*70)
    
    conn = sqlite3.connect("app.db")
    cursor = conn.cursor()
    
    malicious_input = "' OR '1'='1"
    print(f"Ввод пользователя: {malicious_input}")
    print(f"SQL: SELECT * FROM users WHERE email = '{malicious_input}'")
    
    try:
        cursor.execute(f"SELECT * FROM users WHERE email = '{malicious_input}'")
        results = cursor.fetchall()
        print(f"Результат: найдено {len(results)} записей (УЯЗВИМОСТЬ!)")
    except Exception as e:
        print(f"Ошибка: {e}")
    
    conn.close()
    
    # 2. Параметризованный запрос (безопасный)
    print("\n2. ПАРАМЕТРИЗОВАННЫЙ ЗАПРОС (безопасный):")
    print("-"*70)
    
    conn = sqlite3.connect("app.db")
    cursor = conn.cursor()
    
    print(f"Ввод пользователя: {malicious_input}")
    print(f"SQL: SELECT * FROM users WHERE email = ?")
    print(f"Параметр: ('{malicious_input}',)")
    
    cursor.execute("SELECT * FROM users WHERE email = ?", (malicious_input,))
    results = cursor.fetchall()
    print(f"Результат: найдено {len(results)} записей (БЕЗОПАСНО)")
    
    conn.close()
    
    # 3. Тест через API (SQLAlchemy защищает автоматически)
    print("\n3. ТЕСТ ЧЕРЕЗ API (SQLAlchemy):")
    print("-"*70)
    
    try:
        # Пытаемся инъекцию через query parameter
        response = requests.get(
            f"{BASE_URL}/users/search",
            params={"email": malicious_input},
            verify=False
        )
        
        print(f"GET /users/search?email={malicious_input}")
        print(f"Статус: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Результат: найдено {len(data)} записей")
            if len(data) == 0:
                print("✓ SQLAlchemy защитил от инъекции!")
            else:
                print("✗ Инъекция сработала (не должно быть)")
        else:
            print(f"Ответ: {response.json()}")
            
    except Exception as e:
        print(f"Ошибка подключения: {e}")
        print("Запусти uvicorn app.main:app --port 8000 в другом терминале")
    
    print("\n" + "="*70)
    print("ВЫВОД:")
    print("="*70)
    print("\n1. Прямые SQL-запросы уязвимы для инъекций\n"
          "2. Параметризованные запросы безопасны\n"
          "3. SQLAlchemy автоматически параметризует все запросы\n"
          "4. FastAPI + SQLAlchemy = защита от SQL-инъекций из коробки\n"
          "5. Никогда не конкатенируйте пользовательский ввод в SQL\n")


def test_cors():
    """Тест CORS заголовков"""
    print("\n" + "="*70)
    print("ТЕСТ CORS ЗАГОЛОВКОВ")
    print("="*70)
    
    try:
        response = requests.get(
            f"{BASE_URL}/",
            headers={"Origin": "http://localhost"},
            verify=False
        )
        
        print(f"\nЗапрос с Origin: http://localhost")
        print(f"Статус: {response.status_code}")
        print(f"Access-Control-Allow-Origin: {response.headers.get('access-control-allow-origin', 'Not set')}")
        
    except Exception as e:
        print(f"Ошибка: {e}")


if __name__ == "__main__":
    test_sql_injection()
    test_cors()