import requests
import pytest


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def get_first_published_slug(base_url: str) -> str:
    """
    /api/v1/courses/ listesinden ilk yayınlanmış kursun slug'ını alır.
    Bu sayede slug'ı hard-code etmemize gerek kalmaz.
    """
    response = requests.get(f"{base_url}/api/v1/courses/")
    assert response.status_code == 200, "Course list endpoint is not reachable"
    data = response.json()
    results = data.get("results", [])
    assert len(results) > 0, "No published courses found in the database"
    return results[0]["slug"]


# ---------------------------------------------------------------------------
# Test Cases
# ---------------------------------------------------------------------------

class TestCourseCurriculumAPI:
    """
    Test Case #84 — Course Curriculum API

    Azure DevOps Steps karşılıkları:
      Step 1 → test_returns_200_for_valid_slug
      Step 2 → test_response_is_a_list
      Step 3 → test_section_has_required_fields
      Step 4 → test_lesson_has_required_fields
      Step 5 → test_returns_404_for_invalid_slug
      Bonus  → test_sections_are_ordered / test_lessons_are_ordered
    """

    # ------------------------------------------------------------------
    # Step 1: Valid slug → HTTP 200
    # ------------------------------------------------------------------
    def test_returns_200_for_valid_slug(self, base_url):
        """
        Açıklama: Geçerli bir slug ile istek atıldığında API 200 dönmeli.
        Neden önemli: Endpoint erişilebilir mi, temel sağlık kontrolü.
        """
        slug = get_first_published_slug(base_url)
        response = requests.get(f"{base_url}/api/v1/courses/{slug}/curriculum/")
        assert response.status_code == 200, (
            f"Expected 200, got {response.status_code}. "
            f"URL: /api/v1/courses/{slug}/curriculum/"
        )

    # ------------------------------------------------------------------
    # Step 2: Response body bir liste (array) olmalı
    # ------------------------------------------------------------------
    def test_response_is_a_list(self, base_url):
        """
        Açıklama: Curriculum endpoint section listesi döndürür, tek obje değil.
        Neden önemli: Frontend bu datayı döngüyle işliyor, liste olmak zorunda.
        """
        slug = get_first_published_slug(base_url)
        response = requests.get(f"{base_url}/api/v1/courses/{slug}/curriculum/")
        data = response.json()
        assert isinstance(data, list), (
            f"Expected a list, got {type(data).__name__}. Response: {data}"
        )

    # ------------------------------------------------------------------
    # Step 3: Her section'da zorunlu alanlar olmalı
    # ------------------------------------------------------------------
    def test_section_has_required_fields(self, base_url):
        """
        Açıklama: Her section objesi id, title, description, order, lessons içermeli.
        Neden önemli: Frontend bu alanları kullanıyor; eksik alan → sayfa bozulur.
        """
        slug = get_first_published_slug(base_url)
        response = requests.get(f"{base_url}/api/v1/courses/{slug}/curriculum/")
        sections = response.json()

        required_section_fields = {"id", "title", "description", "order", "lessons"}

        for i, section in enumerate(sections):
            missing = required_section_fields - section.keys()
            assert not missing, (
                f"Section [{i}] is missing fields: {missing}. "
                f"Section data: {section}"
            )

    # ------------------------------------------------------------------
    # Step 4: Her lesson'da zorunlu alanlar olmalı
    # ------------------------------------------------------------------
    def test_lesson_has_required_fields(self, base_url):
        """
        Açıklama: Her lesson objesi id, title, duration, order, is_preview içermeli.
        Neden önemli: Müfredat sayfasında ders süresi ve önizleme ikonu gösteriliyor.
        """
        slug = get_first_published_slug(base_url)
        response = requests.get(f"{base_url}/api/v1/courses/{slug}/curriculum/")
        sections = response.json()

        required_lesson_fields = {"id", "title", "duration", "order", "is_preview"}

        for i, section in enumerate(sections):
            for j, lesson in enumerate(section.get("lessons", [])):
                missing = required_lesson_fields - lesson.keys()
                assert not missing, (
                    f"Section [{i}] Lesson [{j}] is missing fields: {missing}. "
                    f"Lesson data: {lesson}"
                )

    # ------------------------------------------------------------------
    # Step 5: Geçersiz slug → HTTP 404
    # ------------------------------------------------------------------
    def test_returns_404_for_invalid_slug(self, base_url):
        """
        Açıklama: Var olmayan bir slug ile istek atılınca API 404 döndürmeli.
        Neden önemli: Hatalı URL'lerde sunucu 500 yerine düzgün hata vermeli.
        """
        response = requests.get(
            f"{base_url}/api/v1/courses/this-course-does-not-exist-xyz/curriculum/"
        )
        assert response.status_code == 404, (
            f"Expected 404 for invalid slug, got {response.status_code}"
        )

    # ------------------------------------------------------------------
    # Bonus: Sections sıralı gelmeli (order alanına göre artan)
    # ------------------------------------------------------------------
    def test_sections_are_ordered(self, base_url):
        """
        Açıklama: Sections, order değerine göre küçükten büyüğe sıralı gelmeli.
        Neden önemli: Backend'de ordering=['order'] tanımlı, bu doğrulanmalı.
        """
        slug = get_first_published_slug(base_url)
        response = requests.get(f"{base_url}/api/v1/courses/{slug}/curriculum/")
        sections = response.json()

        if len(sections) < 2:
            pytest.skip("Not enough sections to verify ordering")

        orders = [s["order"] for s in sections]
        assert orders == sorted(orders), (
            f"Sections are not in ascending order. Got: {orders}"
        )

    # ------------------------------------------------------------------
    # Bonus: Her section içindeki lessons da sıralı gelmeli
    # ------------------------------------------------------------------
    def test_lessons_are_ordered_within_section(self, base_url):
        """
        Açıklama: Her section içindeki dersler order değerine göre sıralı gelmeli.
        Neden önemli: Müfredatta dersler yanlış sırada görünmemeli.
        """
        slug = get_first_published_slug(base_url)
        response = requests.get(f"{base_url}/api/v1/courses/{slug}/curriculum/")
        sections = response.json()

        for i, section in enumerate(sections):
            lessons = section.get("lessons", [])
            if len(lessons) < 2:
                continue
            orders = [l["order"] for l in lessons]
            assert orders == sorted(orders), (
                f"Lessons in section [{i}] ('{section['title']}') are not ordered. "
                f"Got: {orders}"
            )
