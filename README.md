# Ödev 3 — TDD ile Öğrenci Sorgulama

Öğrenci numarasıyla sorgulama yapan küçük bir Django prototipi. Girilen numaraya
karşılık gelen öğrencinin adı ve numarası bir sonuç kartında gösterilir. Uygulama,
S1–S8 senaryoları ve grubun ek senaryosu E1 üzerinden test sürüşlü geliştirme ile
yazılmıştır; her adım Git geçmişinde `[Sx] RED` / `[Sx] GREEN` commit'leriyle
izlenebilir. Veritabanı, POST işlemi veya kullanıcı girişi yoktur.

- GitHub deposu: https://github.com/tunahannaydin/odev3-tdd-ogrenci-sorgulama
- Rapor: `rapor.pdf`, tablolar: `RAPOR_TABLOLARI.md`

## Kurulum

Doğrulanan sürüm Python 3.12'dir. Komutlar bu dosyanın bulunduğu dizinde çalıştırılır:

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux/macOS:        source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py check
```

## Uygulamayı çalıştırma

```bash
python manage.py runserver 127.0.0.1:8000
```

Tarayıcıda <http://127.0.0.1:8000/> açılır. Kayıtlı numaralar: `20260001`,
`20260002`, `20260003`, `02026004`.

## Testler

Tarayıcısız hızlı kontrol (birim + görünüm testleri, sunucu gerekmez):

```bash
python -m pytest -m "not browser" -v
```

Tüm testler (Selenium dahil) iki terminalle çalıştırılır; sanal ortam ikisinde de
etkin olmalıdır. pytest sunucuyu kendisi başlatmaz.

```bash
# Terminal 1
python manage.py runserver 127.0.0.1:8000
# Terminal 2
python -m pytest -v
```

Selenium için Chrome/Chromium gerekir; uygun sürücü ilk çalıştırmada otomatik
indirilir (internet gerekebilir). Tarayıcı varsayılan olarak penceresiz açılır;
`HEADLESS=0` ile pencere gösterilir (PowerShell: `$env:HEADLESS="0"`). Gerekirse
`BASE_URL`, `CHROMEDRIVER` ve `CHROME_BINARY` ortam değişkenleri kullanılabilir.

## Dosyalar

| Dosya | İçerik |
| --- | --- |
| `student_data.py` | Dört kurgusal öğrenci kaydı |
| `student_search.py` | `find_student(students, student_no)`: tam eşleşen kaydın kopyası veya `None` |
| `students/views.py` | `/` görünümü: sorguyu temizler, arar, mesajı ve kartı seçer |
| `students/templates/students/search.html` | Başlık, arama formu, mesaj ve sonuç kartı |
| `tests/test_student_search.py` | Birim testleri (S2–S6, S8) |
| `tests/test_views.py` | Görünüm testleri, Django test istemcisi (S1–S4, S6, E1) |
| `tests/test_functional.py` | Selenium tarayıcı testleri (S1, S2, S4, S7, E1) |

## Senaryolar

| Kod | Davranış | Test düzeyleri |
| --- | --- | --- |
| S1 | İlk açılış: başlık, form ve `Öğrenci numarası giriniz.`; sonuç kartı yok | Görünüm, tarayıcı |
| S2 | `20260001` → Ada Deniz; ad ve numara kartta | Birim, görünüm, tarayıcı |
| S3 | `20260002` → Ege Kaya; sonuç ilk kayda sabitlenmez | Birim, görünüm |
| S4 | `99999999` → `None`; `Öğrenci bulunamadı.`, kart yok | Birim, görünüm, tarayıcı |
| S5 | `2026` → `None`; kısmi eşleşme yok | Birim |
| S6 | Boş sorgu → `None`; `Öğrenci numarası giriniz.`, kart yok | Birim, görünüm |
| S7 | Aynı tarayıcıda `20260001 → 20260002 → 99999999`; kart güncellenir, sonda kaldırılır | Tarayıcı |
| S8 | Kaynak liste, kayıtlar ve sıra korunur; aynı sorgu aynı sonucu verir | Birim |
| E1 | Numaranın çevresindeki boşluklar yok sayılır (başında ve sonunda boşluk olan 20260001 → Ada Deniz); yalnız boşluk boş sorgu sayılır | Görünüm, tarayıcı |

## Arayüz kuralları

Adres `/`, yöntem `GET`, sorgu parametresi `student_no`. Kimlikler: `student-no`
(metin alanı, `required` yok), `search-button`, `search-message`, `student-result`,
`result-student-no`, `result-full-name`. Mesajlar: `Öğrenci numarası giriniz.`,
`Öğrenci bulundu.`, `Öğrenci bulunamadı.` Bütün durumlar HTTP 200 döner; sonuç
kartı yalnızca eşleşmede DOM'a eklenir.
