"""Görünüm (web) testleri: tarayıcı açmadan Django yanıtlarını denetler.

Yanıtlar standart kütüphanedeki html.parser ile ayrıştırılır ve öğeler
README'deki ortak kimliklerle (id) aranır. Böylece testler görsel tasarıma
değil, ortak arayüz kurallarına bağlı kalır.
"""
from html.parser import HTMLParser

import pytest

EMPTY_QUERY_MESSAGE = "Öğrenci numarası giriniz."
FOUND_MESSAGE = "Öğrenci bulundu."
NOT_FOUND_MESSAGE = "Öğrenci bulunamadı."
RESULT_IDS = ("student-result", "result-student-no", "result-full-name")


class Element:
    """Ayrıştırılmış bir HTML öğesi: etiket, nitelikler, üst öğe ve metin."""

    def __init__(self, tag, attrs, parent):
        self.tag = tag
        self.attrs = dict(attrs)
        self.parent = parent
        self.chunks = []

    @property
    def text(self):
        """Öğenin, boşlukları sadeleştirilmiş metni."""
        return " ".join("".join(self.chunks).split())

    def is_inside(self, ancestor):
        node = self.parent
        while node is not None:
            if node is ancestor:
                return True
            node = node.parent
        return False


class _ElementCollector(HTMLParser):
    VOID_TAGS = {
        "area", "base", "br", "col", "embed", "hr", "img", "input",
        "link", "meta", "source", "track", "wbr",
    }

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.elements = []
        self.open_elements = []

    def handle_starttag(self, tag, attrs):
        parent = self.open_elements[-1] if self.open_elements else None
        element = Element(tag, attrs, parent)
        self.elements.append(element)
        if tag not in self.VOID_TAGS:
            self.open_elements.append(element)

    def handle_endtag(self, tag):
        for index in range(len(self.open_elements) - 1, -1, -1):
            if self.open_elements[index].tag == tag:
                del self.open_elements[index:]
                return

    def handle_data(self, data):
        for element in self.open_elements:
            element.chunks.append(data)


class Page:
    """Bir yanıtın HTML'i; öğelere id veya etiket adıyla erişim sağlar."""

    def __init__(self, html):
        collector = _ElementCollector()
        collector.feed(html)
        collector.close()
        self.elements = collector.elements

    def by_id(self, element_id):
        """id'si verilen öğeyi, yoksa None döndürür; id tekil olmalıdır."""
        found = [e for e in self.elements if e.attrs.get("id") == element_id]
        assert len(found) <= 1, f"id={element_id!r} birden fazla öğede var"
        return found[0] if found else None

    def single(self, tag):
        """Sayfada yalnızca bir kez bulunması gereken etiketi döndürür."""
        found = [e for e in self.elements if e.tag == tag]
        assert len(found) == 1, f"<{tag}> sayısı 1 olmalı, {len(found)} bulundu"
        return found[0]

    def text_of(self, element_id):
        element = self.by_id(element_id)
        assert element is not None, f"id={element_id!r} olan öğe sayfada yok"
        return element.text


def get_page(client, query=None):
    """'/' adresine GET isteği gönderir; 200 yanıtını ayrıştırarak döndürür."""
    response = client.get("/", query or {})
    assert response.status_code == 200
    return Page(response.content.decode("utf-8"))


def assert_no_result_card(page):
    """Sonuç kartı ve alanları DOM'da hiç bulunmamalıdır (gizlemek yetmez)."""
    for element_id in RESULT_IDS:
        assert page.by_id(element_id) is None, f"id={element_id!r} DOM'da olmamalı"


def assert_result_card(page, student_no, full_name):
    """Sonuç kartında yalnızca beklenen öğrencinin numarası ve adı bulunur."""
    card = page.by_id("student-result")
    assert card is not None, "id='student-result' olan sonuç kartı yok"
    assert page.text_of("result-student-no") == student_no
    assert page.text_of("result-full-name") == full_name
    assert page.by_id("result-student-no").is_inside(card)
    assert page.by_id("result-full-name").is_inside(card)


# --- S1: İlk açılış ----------------------------------------------------------

def test_s1_page_heading(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "Öğrenci Sorgulama" in response.content.decode("utf-8")


def test_s1_heading_is_shown_as_h1(client):
    page = get_page(client)

    assert page.single("h1").text == "Öğrenci Sorgulama"


def test_s1_search_form_sends_get_request_to_root(client):
    form = get_page(client).single("form")

    assert form.attrs.get("method", "get").lower() == "get"
    assert form.attrs.get("action", "") in ("", "/")


def test_s1_student_number_field(client):
    page = get_page(client)
    field = page.by_id("student-no")

    assert field is not None, "id='student-no' olan giriş alanı yok"
    assert field.tag == "input"
    assert field.attrs.get("name") == "student_no"
    assert field.attrs.get("type") == "text"
    assert "required" not in field.attrs
    assert field.is_inside(page.single("form"))


def test_s1_search_button(client):
    page = get_page(client)
    button = page.by_id("search-button")

    assert button is not None, "id='search-button' olan düğme yok"
    assert button.tag in ("button", "input")
    assert button.attrs.get("type", "submit") == "submit"
    assert button.is_inside(page.single("form"))


def test_s1_guidance_message(client):
    page = get_page(client)

    assert page.text_of("search-message") == EMPTY_QUERY_MESSAGE


def test_s1_no_result_card_on_first_visit(client):
    assert_no_result_card(get_page(client))


# --- S2: 20260001 → Ada Deniz ------------------------------------------------

def test_s2_found_message_for_known_number(client):
    page = get_page(client, {"student_no": "20260001"})

    assert page.text_of("search-message") == FOUND_MESSAGE


def test_s2_result_card_shows_ada_deniz(client):
    page = get_page(client, {"student_no": "20260001"})

    assert_result_card(page, "20260001", "Ada Deniz")


# --- S3: 20260002 → Ege Kaya; sonuç ilk kayda sabitlenmez ------------------

@pytest.mark.parametrize(
    ("student_no", "full_name"),
    [
        ("20260002", "Ege Kaya"),
        ("20260003", "İpek Şen"),
        ("02026004", "Oğuz Eren"),
    ],
    ids=["20260002", "20260003", "02026004"],
)
def test_s3_result_card_is_not_fixed_to_first_record(client, student_no, full_name):
    page = get_page(client, {"student_no": student_no})

    assert page.text_of("search-message") == FOUND_MESSAGE
    assert_result_card(page, student_no, full_name)
    assert "Ada Deniz" not in page.text_of("student-result")


# --- S4: 99999999 → bulunamadı mesajı; sonuç kartı yok ----------------------

def test_s4_not_found_message_for_unknown_number(client):
    page = get_page(client, {"student_no": "99999999"})

    assert page.text_of("search-message") == NOT_FOUND_MESSAGE


def test_s4_no_result_card_for_unknown_number(client):
    assert_no_result_card(get_page(client, {"student_no": "99999999"}))


# --- S6: Boş sorgu → numara giriniz mesajı; sonuç kartı yok ----------------

def test_s6_empty_query_shows_guidance_message(client):
    page = get_page(client, {"student_no": ""})

    assert page.text_of("search-message") == EMPTY_QUERY_MESSAGE


def test_s6_no_result_card_for_empty_query(client):
    assert_no_result_card(get_page(client, {"student_no": ""}))


# --- E1 (ek senaryo): Numaranın çevresindeki boşluklar yok sayılır ---------

@pytest.mark.parametrize(
    ("query", "student_no", "full_name"),
    [
        ("  20260001  ", "20260001", "Ada Deniz"),
        (" 02026004", "02026004", "Oğuz Eren"),  # temizlik baştaki sıfırı silmez
    ],
    ids=["bas-ve-son-bosluk", "bastaki-sifir-korunur"],
)
def test_e1_spaces_around_number_are_ignored(client, query, student_no, full_name):
    page = get_page(client, {"student_no": query})

    assert page.text_of("search-message") == FOUND_MESSAGE
    assert_result_card(page, student_no, full_name)


def test_e1_whitespace_only_query_counts_as_empty(client):
    page = get_page(client, {"student_no": "   "})

    assert page.text_of("search-message") == EMPTY_QUERY_MESSAGE
    assert_no_result_card(page)
