from django.shortcuts import render

from student_data import STUDENTS
from student_search import find_student

EMPTY_QUERY_MESSAGE = "Öğrenci numarası giriniz."
FOUND_MESSAGE = "Öğrenci bulundu."
NOT_FOUND_MESSAGE = "Öğrenci bulunamadı."


def search(request):
    """GET ile gelen öğrenci numarasını arar ve sonucu gösterir."""
    context = {"message": EMPTY_QUERY_MESSAGE, "student": None}
    if "student_no" in request.GET:
        student = find_student(STUDENTS, request.GET["student_no"])
        context["student"] = student
        context["message"] = FOUND_MESSAGE if student is not None else NOT_FOUND_MESSAGE
    return render(request, "students/search.html", context)
