from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from .models import Application, Comment, StatusHistory, TripPurpose


class BaseTestCase(TestCase):
    def setUp(self):
        self.purpose = TripPurpose.objects.create(name="Conference")
        self.app = Application.objects.create(
            purpose=self.purpose,
            description="Test trip",
            field="Sales",
            start_date=timezone.now() + timedelta(days=1),
            end_date=timezone.now() + timedelta(days=5),
            importance=3,
            email="user@example.com",
            status="PENDING",
        )


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------
class ModelTests(BaseTestCase):
    def test_trip_purpose_str(self):
        self.assertEqual(str(self.purpose), "Conference")

    def test_application_str(self):
        self.assertIn("Sales", str(self.app))

    def test_comment_str(self):
        comment = Comment.objects.create(text="hi", parent_id=self.app)
        self.assertIn("hi", str(comment))

    def test_status_history_str(self):
        history = StatusHistory.objects.create(prev="PENDING", new="APPROVED", parent_id=self.app)
        self.assertIn("PENDING -> APPROVED", str(history))


# ---------------------------------------------------------------------------
# HTML views
# ---------------------------------------------------------------------------
class IndexViewTests(BaseTestCase):
    def test_index_counts(self):
        resp = self.client.get(reverse("index"))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.context["total"], 1)
        self.assertEqual(resp.context["pending"], 1)
        self.assertEqual(resp.context["approved"], 0)
        self.assertEqual(resp.context["rejected"], 0)


class TripListViewTests(BaseTestCase):
    def test_list_all(self):
        resp = self.client.get(reverse("trip_list"))
        self.assertEqual(resp.status_code, 200)
        self.assertIn(self.app, resp.context["applications"])

    def test_filter_by_status(self):
        resp = self.client.get(reverse("trip_list"), {"status": "APPROVED"})
        self.assertNotIn(self.app, resp.context["applications"])

    def test_all_statuses_option_shows_everything(self):
        resp = self.client.get(reverse("trip_list"), {"status": "", "q": ""})
        self.assertEqual(resp.status_code, 200)
        self.assertIn(self.app, resp.context["applications"])

    def test_search_by_query(self):
        resp = self.client.get(reverse("trip_list"), {"q": "Sales"})
        self.assertIn(self.app, resp.context["applications"])

    def test_search_by_purpose_name(self):
        resp = self.client.get(reverse("trip_list"), {"q": "Conference"})
        self.assertIn(self.app, resp.context["applications"])

    def test_search_by_email(self):
        resp = self.client.get(reverse("trip_list"), {"q": "user@example.com"})
        self.assertIn(self.app, resp.context["applications"])

    def test_search_by_description(self):
        resp = self.client.get(reverse("trip_list"), {"q": "Test trip"})
        self.assertIn(self.app, resp.context["applications"])

    def test_search_no_match(self):
        resp = self.client.get(reverse("trip_list"), {"q": "nonexistent-xyz"})
        self.assertNotIn(self.app, resp.context["applications"])


class TripDetailViewTests(BaseTestCase):
    def test_detail_ok(self):
        resp = self.client.get(reverse("trip_detail", args=[self.app.pk]))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.context["app"], self.app)

    def test_detail_404(self):
        resp = self.client.get(reverse("trip_detail", args=[9999]))
        self.assertEqual(resp.status_code, 404)


class TripCreateViewTests(BaseTestCase):
    def test_get_form(self):
        resp = self.client.get(reverse("trip_create"))
        self.assertEqual(resp.status_code, 200)

    def test_post_creates_application(self):
        data = {
            "purpose": self.purpose.pk,
            "description": "New trip",
            "field": "Marketing",
            "start_date": (timezone.now() + timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S"),
            "end_date": (timezone.now() + timedelta(days=2)).strftime("%Y-%m-%d %H:%M:%S"),
            "importance": 2,
            "email": "new@example.com",
        }
        resp = self.client.post(reverse("trip_create"), data)
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(Application.objects.filter(field="Marketing").exists())


class TripUpdateViewTests(BaseTestCase):
    def test_update(self):
        data = {
            "purpose": self.purpose.pk,
            "description": "Updated",
            "field": "Updated field",
            "start_date": self.app.start_date.strftime("%Y-%m-%d %H:%M:%S"),
            "end_date": self.app.end_date.strftime("%Y-%m-%d %H:%M:%S"),
            "importance": 4,
            "email": self.app.email,
        }
        resp = self.client.post(reverse("trip_edit", args=[self.app.pk]), data)
        self.assertEqual(resp.status_code, 302)
        self.app.refresh_from_db()
        self.assertEqual(self.app.field, "Updated field")


class TripDeleteViewTests(BaseTestCase):
    def test_get_confirm_page(self):
        resp = self.client.get(reverse("trip_delete", args=[self.app.pk]))
        self.assertEqual(resp.status_code, 200)

    def test_post_deletes(self):
        resp = self.client.post(reverse("trip_delete", args=[self.app.pk]))
        self.assertEqual(resp.status_code, 302)
        self.assertFalse(Application.objects.filter(pk=self.app.pk).exists())


class TripStatusViewTests(BaseTestCase):
    def test_get_form(self):
        resp = self.client.get(reverse("trip_status", args=[self.app.pk]))
        self.assertEqual(resp.status_code, 200)

    def test_post_changes_status(self):
        resp = self.client.post(reverse("trip_status", args=[self.app.pk]), {"status": "APPROVED"})
        self.assertEqual(resp.status_code, 302)
        self.app.refresh_from_db()
        self.assertEqual(self.app.status, "APPROVED")
        self.assertTrue(StatusHistory.objects.filter(parent_id=self.app).exists())


class AddCommentViewTests(BaseTestCase):
    def test_get_form(self):
        resp = self.client.get(reverse("add_comment", args=[self.app.pk]))
        self.assertEqual(resp.status_code, 200)

    def test_post_comment(self):
        resp = self.client.post(reverse("add_comment", args=[self.app.pk]), {"text": "nice"})
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(Comment.objects.filter(text="nice", parent_id=self.app).exists())


class PurposeViewTests(BaseTestCase):
    def test_purpose_list(self):
        resp = self.client.get(reverse("purpose_list"))
        self.assertEqual(resp.status_code, 200)

    def test_purpose_detail(self):
        resp = self.client.get(reverse("purpose_detail", args=[self.purpose.pk]))
        self.assertEqual(resp.status_code, 200)
        self.assertIn(self.app, resp.context["applications"])


class Custom404Tests(BaseTestCase):
    def test_404_page(self):
        resp = self.client.get("/does-not-exist/")
        self.assertEqual(resp.status_code, 404)


class SeedDataViewTests(TestCase):
    def test_seed_creates_data(self):
        resp = self.client.get("/seed/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(Application.objects.count(), 5)
        self.assertEqual(TripPurpose.objects.count(), 3)
        self.assertEqual(Comment.objects.count(), 2)
        self.assertEqual(StatusHistory.objects.count(), 2)


# ---------------------------------------------------------------------------
# REST API views
# ---------------------------------------------------------------------------
class ApiTestCase(BaseTestCase):
    def setUp(self):
        super().setUp()
        self.client = APIClient()


class BusinessTripListApiTests(ApiTestCase):
    def test_list(self):
        resp = self.client.get("/api/business-trips/")
        self.assertEqual(resp.status_code, 200)

    def test_create(self):
        payload = {
            "purpose": self.purpose.pk,
            "description": "API trip",
            "field": "Engineering",
            "start_date": (timezone.now() + timedelta(days=1)).isoformat(),
            "end_date": (timezone.now() + timedelta(days=2)).isoformat(),
            "importance": 3,
            "email": "api@example.com",
            "status": "PENDING",
            "is_deleted": False,
        }
        resp = self.client.post("/api/business-trips/", payload, format="json")
        self.assertEqual(resp.status_code, 201)

    def test_search_by_purpose_name(self):
        resp = self.client.get("/api/business-trips/", {"q": "Conference"})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.data), 1)

    def test_search_by_field(self):
        resp = self.client.get("/api/business-trips/", {"q": "Sales"})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.data), 1)

    def test_search_by_email(self):
        resp = self.client.get("/api/business-trips/", {"q": "user@example.com"})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.data), 1)

    def test_search_by_description(self):
        resp = self.client.get("/api/business-trips/", {"q": "Test trip"})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.data), 1)

    def test_search_no_match(self):
        resp = self.client.get("/api/business-trips/", {"q": "nonexistent-xyz"})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.data), 0)


class BusinessTripDetailApiTests(ApiTestCase):
    def test_retrieve(self):
        resp = self.client.get(f"/api/business-trips/{self.app.pk}/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data["id"], self.app.pk)

    def test_retrieve_not_found(self):
        resp = self.client.get("/api/business-trips/9999/")
        self.assertEqual(resp.status_code, 404)


class BusinessTripEditApiTests(ApiTestCase):
    def test_full_edit(self):
        payload = {
            "purpose": self.purpose.pk,
            "description": "Edited",
            "field": "Finance",
            "start_date": self.app.start_date.isoformat(),
            "end_date": self.app.end_date.isoformat(),
            "importance": 5,
            "email": self.app.email,
            "status": "PENDING",
            "is_deleted": False,
        }
        resp = self.client.put(f"/api/business-trips/{self.app.pk}/put/", payload, format="json")
        self.assertEqual(resp.status_code, 200)

    def test_partial_edit(self):
        resp = self.client.patch(
            f"/api/business-trips/{self.app.pk}/patch/", {"field": "Patched"}, format="json"
        )
        self.assertEqual(resp.status_code, 200)

    def test_delete(self):
        resp = self.client.delete(f"/api/business-trips/{self.app.pk}/delete/")
        self.assertEqual(resp.status_code, 204)
        self.app.refresh_from_db()
        self.assertTrue(self.app.is_deleted)

    def test_edit_not_found(self):
        resp = self.client.patch("/api/business-trips/9999/patch/", {"field": "x"}, format="json")
        self.assertEqual(resp.status_code, 404)


class CommentsApiTests(ApiTestCase):
    def test_list_comments(self):
        Comment.objects.create(text="hello", parent_id=self.app)
        resp = self.client.get(f"/api/business-trips/{self.app.pk}/comments/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.data), 1)

    def test_create_comment(self):
        resp = self.client.post(
            f"/api/business-trips/{self.app.pk}/comments/", {"text": "new comment"}, format="json"
        )
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(Comment.objects.filter(parent_id=self.app).count(), 1)


class HistoryApiTests(ApiTestCase):
    def test_history_list(self):
        StatusHistory.objects.create(prev="PENDING", new="APPROVED", parent_id=self.app)
        resp = self.client.get(f"/api/business-trips/{self.app.pk}/history/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.data), 1)


class ChangeStatusApiTests(ApiTestCase):
    def test_change_status(self):
        resp = self.client.patch(
            f"/api/business-trips/{self.app.pk}/status/", {"status": "APPROVED"}, format="json"
        )
        self.assertEqual(resp.status_code, 200)
        self.app.refresh_from_db()
        self.assertEqual(self.app.status, "APPROVED")
        self.assertEqual(StatusHistory.objects.filter(parent_id=self.app).count(), 1)


class SearchAndListingApiTests(ApiTestCase):
    def test_search(self):
        resp = self.client.get("/api/business-trips/search/", {"q": "Conference"})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.data), 1)

    def test_search_by_field(self):
        resp = self.client.get("/api/business-trips/search/", {"q": "Sales"})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.data), 1)

    def test_search_by_email(self):
        resp = self.client.get("/api/business-trips/search/", {"q": "user@example.com"})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.data), 1)

    def test_recent(self):
        resp = self.client.get("/api/business-trips/recent/")
        self.assertEqual(resp.status_code, 200)

    def test_random(self):
        resp = self.client.get("/api/business-trips/random/")
        self.assertEqual(resp.status_code, 200)

    def test_count(self):
        resp = self.client.get("/api/business-trips/count/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data["total"], 1)

    def test_filters(self):
        resp = self.client.get("/api/business-trips/filters/")
        self.assertEqual(resp.status_code, 200)

    def test_similar(self):
        other = Application.objects.create(
            purpose=self.purpose,
            description="other",
            field="X",
            start_date=timezone.now(),
            end_date=timezone.now() + timedelta(days=1),
            importance=1,
            email="x@example.com",
            status="PENDING",
        )
        resp = self.client.get(f"/api/business-trips/{self.app.pk}/similar/")
        self.assertEqual(resp.status_code, 200)
        ids = [item["id"] for item in resp.data]
        self.assertIn(other.pk, ids)
        self.assertNotIn(self.app.pk, ids)
