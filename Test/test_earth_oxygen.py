import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import re
import time


class TestEarthOxygen:
    
    def test_earth_oxygen_content(self, driver, wait):
        """Тест проверяет, что содержание кислорода в атмосфере Земли равно 20.95%"""
        
        try:
            # 1. Открываем Wikipedia
            driver.get("https://www.wikipedia.org")
            print("✓ Wikipedia открыта")
            
            # 2. Находим поле поиска и вводим "Земля"
            search_input = wait.until(
                EC.presence_of_element_located((By.ID, "searchInput"))
            )
            search_input.clear()
            search_input.send_keys("Земля")
            print("✓ Введен поисковый запрос 'Земля'")
            
            # 3. Нажимаем кнопку поиска
            search_button = wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "button[type='submit']"))
            )
            search_button.click()
            print("✓ Нажата кнопка поиска")
            
            # 4. Ожидаем загрузки страницы и проверяем заголовок
            wait.until(
                EC.presence_of_element_located((By.ID, "firstHeading"))
            )
            print(f"✓ Страница загружена. URL: {driver.current_url}")
            
            # 5. Прокручиваем страницу для загрузки контента
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight/3);")
            time.sleep(2)
            
            # Пробуем найти раздел с атмосферой
            try:
                atmosphere_section = wait.until(
                    EC.presence_of_element_located(
                        (By.XPATH, "//span[contains(text(), 'Атмосфера') or contains(text(), 'Атмосфер') or contains(text(), 'Atmosphere')]")
                    )
                )
                driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", atmosphere_section)
                time.sleep(2)
                print("✓ Найден раздел с атмосферой")
            except TimeoutException:
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight/2);")
                time.sleep(2)
                print("⚠ Раздел 'Атмосфера' не найден, продолжаем поиск")
            
            # 6. Ищем информацию о кислороде в таблицах
            print("🔍 Ищем информацию о кислороде в таблицах...")
            tables = driver.find_elements(By.CSS_SELECTOR, "table.wikitable, table.infobox, table")
            print(f"✓ Найдено таблиц: {len(tables)}")
            
            oxygen_found = False
            oxygen_percentage = None
            
            # Паттерны для поиска процента
            percentage_patterns = [
                r'(\d+[.,]\d+)\s*%',  # "20.95%" или "20,95 %"
                r'(\d+[.,]\d+)%',     # "20.95%"
            ]
            
            # Ищем в таблицах - по строкам
            for i, table in enumerate(tables):
                try:
                    driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", table)
                    time.sleep(0.5)
                    
                    # Получаем все строки таблицы
                    rows = table.find_elements(By.TAG_NAME, "tr")
                    
                    for row in rows:
                        row_text = row.text.lower()
                        
                        # Проверяем, содержит ли строка упоминание кислорода
                        if any(keyword in row_text for keyword in ['кислород', 'oxygen', 'o₂', 'o2']):
                            print(f"  Найдена строка с кислородом в таблице #{i+1}: {row_text[:200]}")
                            
                            # Ищем процент в этой строке
                            for pattern in percentage_patterns:
                                matches = re.findall(pattern, row.text, re.IGNORECASE)
                                for match in matches:
                                    try:
                                        pct_value = float(match.replace(',', '.'))
                                        if 15.0 <= pct_value <= 25.0:
                                            oxygen_percentage = pct_value
                                            oxygen_found = True
                                            print(f"✓ Найдено содержание кислорода: {oxygen_percentage}%")
                                            print(f"  Полная строка: {row.text[:300]}")
                                            break
                                    except ValueError:
                                        continue
                                if oxygen_found:
                                    break
                            
                            if oxygen_found:
                                break
                    
                    if oxygen_found:
                        break
                    
                    # Альтернативный поиск: ищем в ячейках таблицы
                    if not oxygen_found:
                        cells = table.find_elements(By.TAG_NAME, "td")
                        for cell in cells:
                            cell_text = cell.text
                            
                            # Если ячейка содержит кислород
                            if any(keyword in cell_text.lower() for keyword in ['кислород', 'oxygen', 'o₂', 'o2']):
                                # Ищем процент в соседних ячейках или в той же строке
                                try:
                                    parent_row = cell.find_element(By.XPATH, "./..")
                                    row_cells = parent_row.find_elements(By.TAG_NAME, "td")
                                    
                                    for row_cell in row_cells:
                                        cell_text_full = row_cell.text
                                        for pattern in percentage_patterns:
                                            matches = re.findall(pattern, cell_text_full, re.IGNORECASE)
                                            for match in matches:
                                                try:
                                                    pct_value = float(match.replace(',', '.'))
                                                    if 15.0 <= pct_value <= 25.0:
                                                        oxygen_percentage = pct_value
                                                        oxygen_found = True
                                                        print(f"✓ Найдено в ячейке: {oxygen_percentage}%")
                                                        print(f"  Текст строки: {parent_row.text[:300]}")
                                                        break
                                                except ValueError:
                                                    continue
                                            if oxygen_found:
                                                break
                                        if oxygen_found:
                                            break
                                except:
                                    pass
                                
                                if oxygen_found:
                                    break
                        
                        if oxygen_found:
                            break
                    
                except Exception as e:
                    print(f"⚠ Ошибка при обработке таблицы #{i+1}: {e}")
                    continue
            
            # Если не нашли в таблицах, ищем в основном тексте
            if not oxygen_found:
                print("🔍 Ищем информацию о кислороде в основном тексте страницы...")
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
                
                page_text = driver.find_element(By.TAG_NAME, "body").text
                print(f"✓ Получен текст страницы (длина: {len(page_text)} символов)")
                
                # Паттерны для поиска кислорода с процентом
                oxygen_patterns = [
                    r"[Кк]ислород[^.]{0,100}?(\d+[.,]\d+)\s*%",
                    r"(\d+[.,]\d+)\s*%[^.]{0,100}?[Кк]ислород",
                    r"O₂[^.]{0,100}?(\d+[.,]\d+)\s*%",
                    r"(\d+[.,]\d+)\s*%[^.]{0,100}?O₂",
                    r"O2[^.]{0,100}?(\d+[.,]\d+)\s*%",
                    r"oxygen[^.]{0,100}?(\d+[.,]\d+)\s*%",
                ]
                
                for pattern in oxygen_patterns:
                    oxygen_match = re.search(pattern, page_text, re.IGNORECASE)
                    if oxygen_match:
                        oxygen_content = oxygen_match.group(1).replace(',', '.')
                        try:
                            oxygen_percentage = float(oxygen_content)
                            if 15.0 <= oxygen_percentage <= 25.0:
                                oxygen_found = True
                                print(f"✓ Найдено содержание кислорода: {oxygen_percentage}%")
                                print(f"  Контекст: {page_text[max(0, oxygen_match.start()-150):oxygen_match.end()+150]}")
                                break
                        except ValueError:
                            continue
            
            # Проверка результата
            if not oxygen_found or oxygen_percentage is None:
                driver.save_screenshot("debug_oxygen_search.png")
                print("✗ Скриншот сохранен: debug_oxygen_search.png")
                
                # Детальный анализ
                try:
                    page_text = driver.find_element(By.TAG_NAME, "body").text
                    
                    # Ищем все упоминания кислорода
                    oxygen_mentions = re.findall(r'[Кк]ислород[^.]{0,300}', page_text, re.IGNORECASE)
                    print(f"✗ Найдено упоминаний 'кислород': {len(oxygen_mentions)}")
                    if oxygen_mentions:
                        print("  Первые 5 примеров:")
                        for mention in oxygen_mentions[:5]:
                            print(f"    - {mention[:200]}...")
                    
                    # Показываем содержимое таблиц с кислородом
                    print("\n🔍 Анализ таблиц с упоминанием кислорода:")
                    for i, table in enumerate(tables[:10]):
                        try:
                            table_text = table.text.lower()
                            if any(keyword in table_text for keyword in ['кислород', 'oxygen', 'o₂', 'o2']):
                                print(f"\n  Таблица #{i+1}:")
                                rows = table.find_elements(By.TAG_NAME, "tr")
                                for j, row in enumerate(rows[:10]):
                                    row_text = row.text
                                    if any(keyword in row_text.lower() for keyword in ['кислород', 'oxygen', 'o₂', 'o2']):
                                        print(f"    Строка {j+1}: {row_text[:400]}")
                        except:
                            pass
                except Exception as e:
                    print(f"✗ Ошибка при анализе: {e}")
                
                pytest.fail("Не удалось найти информацию о содержании кислорода в атмосфере Земли")
            
            # Проверяем, что содержание кислорода равно 20.95%
            expected_oxygen = 20.95
            tolerance = 0.1
            
            assert abs(oxygen_percentage - expected_oxygen) <= tolerance, \
                f"Содержание кислорода {oxygen_percentage}% не равно ожидаемым {expected_oxygen}% (допуск: ±{tolerance}%)"
            
            print(f"✓ Тест пройден! Найдено: {oxygen_percentage}% (ожидалось: {expected_oxygen}%)")
            
        except Exception as e:
            try:
                driver.save_screenshot("error_screenshot.png")
                print(f"✗ Скриншот ошибки: error_screenshot.png")
            except:
                pass
            raise
    
    def test_negative_search_nonexistent_page(self, driver, wait):
        """Негативный тест: поиск несуществующей страницы"""
        
        try:
            # 1. Открываем Wikipedia
            driver.get("https://www.wikipedia.org")
            time.sleep(2)
            
            # 2. Вводим заведомо несуществующий запрос
            search_input = wait.until(
                EC.presence_of_element_located((By.ID, "searchInput"))
            )
            search_input.clear()
            search_input.send_keys("абвгдеёжзийклмнопрстуфхцчшщъыьэюя1234567890")
            
            # 3. Нажимаем кнопку поиска
            search_button = wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "button[type='submit']"))
            )
            search_button.click()
            
            # 4. Ожидаем загрузки страницы результатов
            time.sleep(3)
            wait.until(
                lambda d: "search" in d.current_url.lower() or 
                         len(d.find_elements(By.CLASS_NAME, "mw-search-nonefound")) > 0 or 
                         len(d.find_elements(By.CSS_SELECTOR, ".mw-search-results")) > 0
            )
            
            print(f"✓ Страница результатов: {driver.current_url}")
            
            # 5. Проверяем отсутствие результатов
            no_results_found = False
            
            no_results_selectors = [
                (By.CLASS_NAME, "mw-search-nonefound"),
                (By.CSS_SELECTOR, ".mw-search-nonefound"),
                (By.XPATH, "//*[contains(text(), 'ничего не найдено')]"),
                (By.XPATH, "//*[contains(text(), 'no results')]"),
                (By.XPATH, "//*[contains(text(), 'соответствий запросу не найдено')]"),
            ]
            
            for selector_type, selector_value in no_results_selectors:
                try:
                    elements = driver.find_elements(selector_type, selector_value)
                    for element in elements:
                        message_text = element.text.lower()
                        if any(phrase in message_text for phrase in [
                            "ничего не найдено", "no results", "did not match", 
                            "не найдено", "соответствий запросу не найдено"
                        ]):
                            no_results_found = True
                            print(f"✓ Найдено сообщение: {message_text[:100]}...")
                            break
                    if no_results_found:
                        break
                except:
                    continue
            
            # Проверяем количество результатов
            if not no_results_found:
                try:
                    search_results = driver.find_elements(By.CSS_SELECTOR, 
                        ".mw-search-result, .searchresult, .mw-search-results li")
                    if len(search_results) == 0:
                        no_results_found = True
                        print("✓ Найдено 0 результатов поиска")
                except:
                    pass
            
            assert no_results_found, \
                f"Ожидалось сообщение об отсутствии результатов. URL: {driver.current_url}"
            
            print("✓ Негативный тест пройден")
            
        except Exception as e:
            try:
                driver.save_screenshot("error_negative_test.png")
                print(f"✗ Скриншот ошибки: error_negative_test.png")
                print(f"✗ URL: {driver.current_url}")
            except:
                pass
            raise


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--html=report.html", "--self-contained-html"])