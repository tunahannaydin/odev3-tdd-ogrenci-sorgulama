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
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

EMPTY_QUERY_MESSAGE = "Öğrenci numarası giriniz."
FOUND_MESSAGE = "Öğrenci bulundu."
NOT_FOUND_MESSAGE = "Öğrenci bulunamadı."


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

    # --- Yardımcılar ----------------------------------------------------------

    def search_for(self, student_no):
        """Numarayı alana yazıp aramayı gönderir ve yeni sayfanın yüklenmesini bekler."""
        search_box = self.browser.find_element(By.ID, "student-no")
        search_box.clear()
        search_box.send_keys(student_no)
        self.browser.find_element(By.ID, "search-button").click()
        self.wait_for_new_page(search_box)

    def wait_for_new_page(self, old_element):
        """Eski sayfadaki öğe bayatlayıp yeni sayfa yüklenene kadar bekler.

        Sayfa geçişi sırasında ChromeDriver bazen StaleElementReferenceException
        yerine genel bir WebDriverException ("Node with given id does not belong
        to the document") döndürür; bekleme bu durumda kısa süre sonra yinelenir.
        """
        wait = WebDriverWait(self.browser, 5, ignored_exceptions=(WebDriverException,))
        wait.until(EC.staleness_of(old_element))
        wait.until(
            lambda browser: browser.execute_script("return document.readyState")
            == "complete"
        )

    def message_text(self):
        return self.browser.find_element(By.ID, "search-message").text

    def assert_result_card(self, student_no, full_name):
        card = self.browser.find_element(By.ID, "student-result")
        self.assertTrue(card.is_displayed())
        self.assertEqual(card.find_element(By.ID, "result-student-no").text, student_no)
        self.assertEqual(card.find_element(By.ID, "result-full-name").text, full_name)

    def assert_no_result_card(self):
        cards = self.browser.find_elements(By.ID, "student-result")
        leftover = " | ".join(card.text.replace("\n", " ") for card in cards)
        self.assertEqual(len(cards), 0, f"Sonuç kartı DOM'da olmamalı: {leftover}")

    # --- Senaryolar -----------------------------------------------------------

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

    def test_s2_user_finds_ada_deniz_starting_from_first_visit(self):
        # Kullanıcı sayfayı açar: numara girmesi istenir, sonuç kartı yoktur.
        self.browser.get(self.base_url + "/")
        self.assertEqual(self.message_text(), EMPTY_QUERY_MESSAGE)
        self.assert_no_result_card()

        # 20260001 yazar ve arama düğmesine basar.
        self.search_for("20260001")

        # "Öğrenci bulundu." mesajı ve Ada Deniz'in sonuç kartı görünür.
        self.assertEqual(self.message_text(), FOUND_MESSAGE)
        self.assert_result_card("20260001", "Ada Deniz")

    def test_s4_unknown_number_shows_not_found_without_result_card(self):
        # Kullanıcı kayıtlı olmayan 99999999 numarasını arar.
        self.browser.get(self.base_url + "/")
        self.search_for("99999999")

        # "Öğrenci bulunamadı." mesajı görünür; sonuç kartı oluşturulmaz.
        self.assertEqual(self.message_text(), NOT_FOUND_MESSAGE)
        self.assert_no_result_card()

    def test_s7_consecutive_searches_update_result_in_same_session(self):
        # Kullanıcı aynı tarayıcı oturumunda üç sorguyu art arda yapar.
        self.browser.get(self.base_url + "/")

        # 20260001: Ada Deniz'in kartı görünür.
        self.search_for("20260001")
        self.assertEqual(self.message_text(), FOUND_MESSAGE)
        self.assert_result_card("20260001", "Ada Deniz")

        # 20260002: kart Ege Kaya ile güncellenir; tek kart vardır, Ada Deniz kalmaz.
        self.search_for("20260002")
        self.assertEqual(self.message_text(), FOUND_MESSAGE)
        self.assert_result_card("20260002", "Ege Kaya")
        self.assertEqual(len(self.browser.find_elements(By.ID, "student-result")), 1)
        self.assertNotIn("Ada Deniz", self.browser.find_element(By.TAG_NAME, "body").text)

        # 99999999: bulunamadı mesajı görünür ve önceki kart kaldırılır.
        self.search_for("99999999")
        self.assertEqual(self.message_text(), NOT_FOUND_MESSAGE)
        self.assert_no_result_card()
        self.assertNotIn("Ege Kaya", self.browser.find_element(By.TAG_NAME, "body").text)

    def test_e1_spaces_around_number_are_ignored(self):
        # Kullanıcı numarayı çevresinde boşluklarla girer (ör. kopyala-yapıştır).
        self.browser.get(self.base_url + "/")
        self.search_for("  20260001  ")

        # Boşluklar yok sayılır; Ada Deniz bulunur.
        self.assertEqual(self.message_text(), FOUND_MESSAGE)
        self.assert_result_card("20260001", "Ada Deniz")
