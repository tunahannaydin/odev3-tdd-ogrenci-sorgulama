"""find_student için birim testleri (senaryo sırasıyla).

Her test, ortak öğrenci kayıtlarının kendine ait bir kopyasıyla çalışır;
böylece bir testte olabilecek değişiklik diğer testleri etkilemez.
"""
import copy

import pytest

from student_data import STUDENTS
from student_search import find_student


@pytest.fixture
def students():
    """Ortak öğrenci kayıtlarının teste özel derin kopyası."""
    return copy.deepcopy(STUDENTS)


# --- S2: 20260001 → Ada Deniz ------------------------------------------------

def test_s2_finds_ada_deniz_by_student_no(students):
    result = find_student(students, "20260001")

    assert result == {"student_no": "20260001", "full_name": "Ada Deniz"}


# --- S3: 20260002 → Ege Kaya; sonuç ilk kayda sabitlenmez ------------------

@pytest.mark.parametrize(
    ("student_no", "full_name"),
    [
        ("20260002", "Ege Kaya"),
        ("20260003", "İpek Şen"),
        ("02026004", "Oğuz Eren"),  # baştaki sıfır korunur
    ],
    ids=["20260002", "20260003", "02026004"],
)
def test_s3_finds_matching_record_not_the_first_one(students, student_no, full_name):
    result = find_student(students, student_no)

    assert result == {"student_no": student_no, "full_name": full_name}


# --- S4: Kayıtlı olmayan numara → None --------------------------------------

def test_s4_unknown_student_no_returns_none(students):
    assert find_student(students, "99999999") is None


# --- S5: Numaranın bir kısmı eşleşme sayılmaz -------------------------------

@pytest.mark.parametrize(
    "partial_no",
    [
        "2026",      # senaryodaki örnek: numaraların ortak başlangıcı
        "2026000",   # bir hanesi eksik numara
        "0001",      # 20260001'in sonu
        "2026004",   # 02026004'ün baştaki sıfırı atılmış hâli
    ],
)
def test_s5_partial_student_no_is_not_a_match(students, partial_no):
    assert find_student(students, partial_no) is None


# --- S6: Boş sorgu → None ----------------------------------------------------

def test_s6_empty_query_returns_none(students):
    assert find_student(students, "") is None
