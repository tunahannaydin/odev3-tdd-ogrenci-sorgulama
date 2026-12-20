"""Selenium ile gerçek kullanıcı akışlarını denetleyen tarayıcı testleri.

Testler ayrı bir terminalde başlatılmış sunucuya bağlanır (varsayılan
http://127.0.0.1:8000); pytest sunucuyu kendiliğinden açmaz. Her test kendi
tarayıcısını açıp kapattığı için testler birbirinden bağımsızdır.
Metotlar yalnızca self alır; pytest fixture parametresi eklenmez.
"""
import os
import unittest

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

EMPTY_QUERY_MESSAGE = "Öğrenci numarası giriniz."


@pytest.mark.browser
class StudentSearchFunctionalTests(unittest.TestCase):
    def setUp(self):
        options = webdriver.ChromeOptions()
        if os.environ.get("HEADLESS", "1") == "1":
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1280,900")
        options.add_argument("--disable-dev-shm-usage")
        if os.environ.get("CHROME_NO_SANDBOX") == "1":
            options.add_argument("--no-sandbox")
        if os.environ.get("CHROME_BINARY"):
            options.binary_location = os.environ["CHROME_BINARY"]
        service = (
            Service(executable_path=os.environ["CHROMEDRIVER"])
            if os.environ.get("CHROMEDRIVER")
            else Service()
        )
        self.browser = webdriver.Chrome(service=service, options=options)
        self.browser.set_page_load_timeout(10)
        self.wait = WebDriverWait(self.browser, 5)
        self.base_url = os.environ.get("BASE_URL", "http://127.0.0.1:8000")

    def tearDown(self):
        if hasattr(self, "browser"):
            self.browser.quit()

    def test_s1_initial_page_shows_form_and_guidance_without_result(self):
        # Kullanıcı sorgulama sayfasını ilk kez açar.
        self.browser.get(self.base_url + "/")

        # Sayfanın başlığında "Öğrenci Sorgulama" yazar.
        heading = self.browser.find_element(By.TAG_NAME, "h1")
        self.assertEqual(heading.text, "Öğrenci Sorgulama")

        # Boş bir numara alanı ve arama düğmesi görünür.
        search_box = self.browser.find_element(By.ID, "student-no")
        self.assertTrue(search_box.is_displayed())
        self.assertEqual(search_box.get_attribute("value"), "")
        self.assertTrue(self.browser.find_element(By.ID, "search-button").is_displayed())

        # Numara girmesi istenir; henüz sonuç kartı yoktur.
        message = self.browser.find_element(By.ID, "search-message")
        self.assertEqual(message.text, EMPTY_QUERY_MESSAGE)
        self.assertEqual(self.browser.find_elements(By.ID, "student-result"), [])
