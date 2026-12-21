from django.shortcuts import render

from student_data import STUDENTS
from student_search import find_student

EMPTY_QUERY_MESSAGE = "Öğrenci numarası giriniz."
FOUND_MESSAGE = "Öğrenci bulundu."
NOT_FOUND_MESSAGE = "Öğrenci bulunamadı."


def search(request):
    """GET ile gelen öğrenci numarasını arar ve sonucu gösterir.

    İlk açılış ve boş sorgu yönlendirme mesajını, eşleşme sonuç kartını,
    eşleşmeyen numara ise kartsız bir bulunamadı mesajını gösterir.
    Numaranın çevresindeki boşluklar aramadan önce temizlenir (E1).
    """
    student_no = request.GET.get("student_no", "").strip()
    student = find_student(STUDENTS, student_no)
    if student is not None:
        message = FOUND_MESSAGE
    elif student_no:
        message = NOT_FOUND_MESSAGE
    else:
        message = EMPTY_QUERY_MESSAGE
    return render(
        request,
        "students/search.html",
        {"message": message, "student": student},
    )
