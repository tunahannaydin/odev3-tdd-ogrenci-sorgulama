"""Öğrenci numarasıyla kayıt arayan işlev."""


def find_student(students, student_no):
    """Numarası tam eşleşen öğrenci kaydını veya None döndürür.

    students: student_no ve full_name alanlı sözlüklerden oluşan liste.
    student_no: aranacak öğrenci numarası; str türündedir.

    Eşleşmede ilgili kayda eşit bir sözlük döndürülür. Boş dize veya
    eşleşmeyen numara için None döndürülür. Kısmi eşleşme yapılmaz.
    Öğrenci numaralarının başındaki sıfırlar korunur.
    Kaynak liste, kayıtlar ve kayıt sırası değiştirilmez.
    """
    for student in students:
        if student["student_no"] == student_no:
            # Kopya döndürülür; çağıranın yaptığı değişiklik kaynağa yansımaz.
            return dict(student)
    return None
