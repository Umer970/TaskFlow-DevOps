import os
import uuid

import pytest
from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


BASE_URL = os.getenv("BASE_URL", "http://app:8000")


@pytest.fixture
def driver():
    options = Options()
    options.binary_location = "/usr/bin/firefox-esr"
    options.add_argument("-headless")
    options.set_preference("network.proxy.type", 0)
    options.set_preference("dom.security.https_only_mode", False)
    options.set_preference("dom.security.https_first", False)

    browser = webdriver.Firefox(
        service=Service("/usr/local/bin/geckodriver"),
        options=options,
    )

    try:
        browser.set_page_load_timeout(30)
        browser.get(BASE_URL)

        print("Browser URL:", browser.current_url)
        print("Page title:", browser.title)

        WebDriverWait(browser, 10).until(
            lambda b: b.find_elements(By.ID, "task-input")
        )

        yield browser
    finally:
        browser.quit()


def add_task(driver, title):
    driver.find_element(By.ID, "task-input").send_keys(title)
    driver.find_element(By.ID, "add-button").click()

    WebDriverWait(driver, 10).until(
        lambda b: title in b.find_element(
            By.ID, "task-list"
        ).text
    )


def test_add_task(driver):
    title = f"Selenium Add {uuid.uuid4().hex[:8]}"

    add_task(driver, title)

    assert title in driver.find_element(
        By.ID, "task-list"
    ).text


def test_delete_task(driver):
    title = f"Selenium Delete {uuid.uuid4().hex[:8]}"

    add_task(driver, title)

    for task in driver.find_elements(By.CSS_SELECTOR, ".task"):
        if task.find_element(By.TAG_NAME, "span").text == title:
            task.find_element(
                By.CLASS_NAME, "delete-button"
            ).click()
            break

    WebDriverWait(driver, 10).until(
        lambda b: title not in b.find_element(
            By.ID, "task-list"
        ).text
    )

    assert title not in driver.find_element(
        By.ID, "task-list"
    ).text
