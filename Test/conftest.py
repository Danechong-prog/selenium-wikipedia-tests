import os
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


@pytest.fixture(scope="function")
def driver():
    """Фикстура для инициализации и закрытия WebDriver"""
    # Настройки Chrome
    chrome_options = Options()
    
    # Проверка переменной окружения для headless режима
    # Установите HEADLESS=false для запуска с GUI
    headless = os.getenv("HEADLESS", "false").lower() == "true"
    if headless:
        chrome_options.add_argument("--headless")
    
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-logging"])
    
    # Инициализация драйвера
    driver = None
    try:
        driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),
            options=chrome_options
        )
        
        # Настройка неявных ожиданий
        driver.implicitly_wait(10)
        
        yield driver
        
    finally:
        # Закрытие браузера после теста (гарантированно выполнится)
        if driver:
            try:
                driver.quit()
            except Exception:
                pass  # Игнорируем ошибки при закрытии


@pytest.fixture
def wait(driver):
    """Фикстура для WebDriverWait с таймаутом 15 секунд"""
    return WebDriverWait(driver, 15)