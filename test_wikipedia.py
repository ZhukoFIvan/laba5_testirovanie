"""
Дымовое тестирование сайта ru.wikipedia.org
Инструмент: Selenium WebDriver + pytest

"""

import os
import time

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException

BASE_URL = "https://ru.wikipedia.org"
SCREENSHOTS_DIR = os.path.join(os.path.dirname(__file__), "screenshots")


def screenshot(driver, name: str):
    """Сохраняет скриншот в папку screenshots/."""
    path = os.path.join(SCREENSHOTS_DIR, f"{name}.png")
    driver.save_screenshot(path)
    print(f"  [screenshot] сохранён: {path}")


class TestWikipediaSmoke:
    """Дымовые тесты Wikipedia. 15 тест-кейсов."""

    def test_01_main_page_loads(self, driver):
        """ТК-01: главная страница открывается, заголовок корректен."""
        driver.get(BASE_URL)
        wait = WebDriverWait(driver, 15)
        wait.until(EC.presence_of_element_located((By.ID, "searchInput")))

        assert "Википедия" in driver.title
        screenshot(driver, "01_main_page")

    def test_02_logo_present(self, driver):
        """ТК-02: логотип Википедии отображается на главной странице."""
        driver.get(BASE_URL)
        logo = driver.find_element(By.CSS_SELECTOR, "a.mw-wiki-logo")
        assert logo.is_displayed()
        screenshot(driver, "02_logo")

    def test_03_search_field_present(self, driver):
        """ТК-03: поле поиска присутствует и доступно для ввода."""
        driver.get(BASE_URL)
        field = driver.find_element(By.ID, "searchInput")
        assert field.is_displayed()
        assert field.is_enabled()
        screenshot(driver, "03_search_field")

    def test_04_search_input_text(self, driver):
        """ТК-04: в поле поиска можно ввести текст."""
        driver.get(BASE_URL)
        field = driver.find_element(By.ID, "searchInput")
        field.clear()
        field.send_keys("Искусственный интеллект")
        assert field.get_attribute("value") == "Искусственный интеллект"
        screenshot(driver, "04_search_input")

    def test_05_search_via_button(self, driver):
        """ТК-05: нажатие кнопки поиска открывает страницу результата."""
        driver.get(BASE_URL)
        wait = WebDriverWait(driver, 15)

        field = driver.find_element(By.ID, "searchInput")
        field.clear()
        field.send_keys("Python")

        btn = driver.find_element(By.CSS_SELECTOR, "button[type='submit'], #searchButton")
        btn.click()

        wait.until(EC.presence_of_element_located((By.ID, "firstHeading")))
        heading = driver.find_element(By.ID, "firstHeading").text
        assert "Python" in heading or "питон" in heading.lower()
        screenshot(driver, "05_search_button_result")

    def test_06_search_via_enter(self, driver):
        """ТК-06: нажатие Enter в поле поиска открывает статью."""
        driver.get(BASE_URL)
        wait = WebDriverWait(driver, 15)

        field = driver.find_element(By.ID, "searchInput")
        field.clear()
        field.send_keys("Москва")
        field.send_keys(Keys.ENTER)

        wait.until(EC.presence_of_element_located((By.ID, "firstHeading")))
        heading = driver.find_element(By.ID, "firstHeading").text
        assert "Москва" in heading
        screenshot(driver, "06_search_enter_result")

    def test_07_article_has_content(self, driver):
        """ТК-07: страница статьи содержит непустой текстовый контент."""
        driver.get(f"{BASE_URL}/wiki/Москва")
        wait = WebDriverWait(driver, 15)
        content = wait.until(EC.presence_of_element_located((By.ID, "mw-content-text")))
        assert len(content.text.strip()) > 500
        screenshot(driver, "07_article_content")

    def test_08_scroll_to_toc(self, driver):
        """ТК-08: скролл до блока оглавления по локатору."""
        driver.get(f"{BASE_URL}/wiki/Москва")
        wait = WebDriverWait(driver, 15)
        wait.until(EC.presence_of_element_located((By.ID, "mw-content-text")))

        try:
            toc = driver.find_element(By.ID, "toc")
        except NoSuchElementException:
            toc = driver.find_element(By.CSS_SELECTOR, ".mw-table-of-contents, nav.toc")

        driver.execute_script(
            "arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", toc
        )
        time.sleep(0.5)
        assert toc.is_displayed()
        screenshot(driver, "08_scroll_to_toc")

    def test_09_scroll_to_bottom(self, driver):
        """ТК-09: скролл до конца страницы — футер отображается."""
        driver.get(f"{BASE_URL}/wiki/Москва")
        wait = WebDriverWait(driver, 15)
        wait.until(EC.presence_of_element_located((By.ID, "mw-content-text")))

        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(0.5)

        footer = driver.find_element(By.ID, "footer")
        assert footer.is_displayed()
        screenshot(driver, "09_scroll_bottom")

    def test_10_scroll_back_to_top(self, driver):
        """ТК-10: после скролла вниз можно вернуться наверх."""
        driver.get(f"{BASE_URL}/wiki/Москва")
        wait = WebDriverWait(driver, 15)
        wait.until(EC.presence_of_element_located((By.ID, "mw-content-text")))

        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(0.3)
        driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(0.3)

        pos = driver.execute_script("return window.pageYOffset;")
        assert pos == 0
        screenshot(driver, "10_scroll_top")

    def test_11_internal_link_navigation(self, driver):
        """ТК-11: клик по внутренней ссылке открывает связанную страницу."""
        driver.get(f"{BASE_URL}/wiki/Москва")
        wait = WebDriverWait(driver, 15)
        wait.until(EC.presence_of_element_located((By.ID, "mw-content-text")))

        link = driver.find_element(
            By.CSS_SELECTOR, "#mw-content-text p a[href^='/wiki/']"
        )
        link.click()

        wait.until(EC.presence_of_element_located((By.ID, "firstHeading")))
        assert "wikipedia.org" in driver.current_url
        screenshot(driver, "11_internal_link")

    def test_12_random_article(self, driver):
        """ТК-12: кнопка «Случайная статья» открывает случайную страницу."""
        driver.get(BASE_URL)
        wait = WebDriverWait(driver, 15)

        # Ищем ссылку по тексту — надёжнее чем href, который может меняться
        link = wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//a[contains(., 'Случайная статья') or contains(., 'случайная статья')]")
        ))
        link.click()

        wait.until(EC.presence_of_element_located((By.ID, "firstHeading")))
        heading = driver.find_element(By.ID, "firstHeading").text
        assert len(heading) > 0
        assert "/wiki/" in driver.current_url
        screenshot(driver, "12_random_article")

    def test_13_search_nonexistent(self, driver):
        """ТК-13: поиск несуществующей статьи не вызывает ошибку сервера."""
        driver.get(BASE_URL)
        wait = WebDriverWait(driver, 15)

        field = driver.find_element(By.ID, "searchInput")
        field.clear()
        field.send_keys("xzqwerty12345678nonexistent")
        field.send_keys(Keys.ENTER)

        wait.until(EC.presence_of_element_located((By.ID, "firstHeading")))
        assert "wikipedia.org" in driver.current_url
        screenshot(driver, "13_search_no_results")

    def test_14_navigation_portals(self, driver):
        """ТК-14: переход в раздел «Порталы» через боковое меню."""
        driver.get(BASE_URL)
        wait = WebDriverWait(driver, 15)

        # Ищем ссылку по тексту — надёжнее чем href
        link = wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//a[contains(., 'Порталы') or contains(., 'Портал')]")
        ))
        driver.execute_script("arguments[0].scrollIntoView(true);", link)
        link.click()

        wait.until(EC.presence_of_element_located((By.ID, "firstHeading")))
        heading = driver.find_element(By.ID, "firstHeading").text
        assert len(heading) > 0
        screenshot(driver, "14_portals_page")

    def test_15_title_matches_heading(self, driver):
        """ТК-15: заголовок статьи совпадает с тегом <title> страницы."""
        driver.get(f"{BASE_URL}/wiki/Искусственный_интеллект")
        wait = WebDriverWait(driver, 15)

        heading = wait.until(
            EC.presence_of_element_located((By.ID, "firstHeading"))
        ).text

        assert heading in driver.title
        screenshot(driver, "15_title_matches_heading")