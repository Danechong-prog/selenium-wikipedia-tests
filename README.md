# Автотесты для проверки содержания кислорода в атмосфере Земли

Проект содержит автотесты на Selenium для проверки содержания кислорода в атмосфере Земли на Wikipedia.

## Структура проекта

- `test_earth_oxygen.py` - основные тесты
- `conftest.py` - настройки Selenium WebDriver
- `requirements.txt` - зависимости проекта

## Тесты

1. **test_earth_oxygen_content** - проверяет, что содержание кислорода равно 20.95%
2. **test_negative_search_nonexistent_page** - негативный тест поиска несуществующей страницы

## Запуск тестов

```bash
# Установка зависимостей
pip install -r requirements.txt

# Запуск тестов
python -m pytest test_earth_oxygen.py -v -s

# Запуск с HTML отчетом
python -m pytest test_earth_oxygen.py -v --html=report.html --self-contained-html
