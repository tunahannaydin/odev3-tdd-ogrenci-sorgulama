from django.shortcuts import render

EMPTY_QUERY_MESSAGE = "Öğrenci numarası giriniz."


def search(request):
    """Öğrenci sorgulama sayfasını yönlendirme mesajıyla gösterir."""
    return render(
        request,
        "students/search.html",
        {"message": EMPTY_QUERY_MESSAGE},
    )
