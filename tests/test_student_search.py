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
