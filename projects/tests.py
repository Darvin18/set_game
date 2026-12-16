from django.test import TestCase, override_settings

from users.models import User
from .models import Project


@override_settings(STORAGES={"default": {"BACKEND": "django.core.files.storage.InMemoryStorage"},
                            "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"}})
class MeetingTests(TestCase):
    def setUp(self):
        self.anna = User.objects.create_user("anna@example.com", name="Анна", surname="Носова")
        self.boris = User.objects.create_user("boris@example.com", name="Борис", surname="Орлов")
        self.vera = User.objects.create_user("vera@example.com", name="Вера", surname="Петрова")
        self.client.force_login(self.anna)
        self.client.post("/projects/create-project/", {"name": "Вечер", "status": "open"})
        self.meeting = Project.objects.get()
        self.url = f"/projects/{self.meeting.pk}/"

    def test_permissions_and_closing(self):
        self.assertIn(self.anna, self.meeting.participants.all())
        self.client.force_login(self.boris)
        self.assertEqual(self.client.post(self.url + "edit/").status_code, 403)
        self.assertEqual(self.client.post(self.url + "complete/").status_code, 403)
        for expected in [True, False, True]:
            response = self.client.post(self.url + "toggle-participate/")
            self.assertEqual(response.json()["participating"], expected)
        self.client.force_login(self.anna)
        self.assertContains(self.client.get(self.url), "Борис")
        self.assertEqual(self.client.post(self.url + "complete/").json()["project_status"], "closed")
        self.client.force_login(self.vera)
        self.assertEqual(self.client.post(self.url + "toggle-participate/").status_code, 409)
        self.assertNotIn(self.vera, self.meeting.participants.all())

    def test_favorites_and_filters(self):
        second = Project.objects.create(name="Ещё игра", owner=self.anna)
        other = Project.objects.create(name="Утро", owner=self.boris)
        third = Project.objects.create(name="День", owner=self.vera)
        third.participants.add(self.anna)
        for project in [self.meeting, second]:
            project.participants.add(self.vera)
            self.boris.favorites.add(project)
        self.client.post(f"/projects/{other.pk}/toggle-favorite/")
        self.assertContains(self.client.get("/projects/favorites/"), "Утро")
        self.assertNotContains(self.client.get("/projects/favorites/"), "Ещё игра")
        for key, expected in [
            ("favorite_authors", [self.boris]),
            ("joined_authors", [self.vera, self.anna]),
            ("interested_users", [self.boris]),
            ("my_participants", [self.vera, self.anna]),
        ]:
            page = self.client.get("/users/list/", {"filter": key}).context["page"]
            self.assertEqual(list(page), expected)
        self.client.logout()
        self.assertEqual(self.client.post(self.url + "toggle-favorite/").status_code, 401)
        self.assertEqual(self.client.get("/projects/favorites/").status_code, 302)

    def test_pagination(self):
        for i in range(12):
            Project.objects.create(name=f"Встреча {i}", owner=self.boris)
        self.assertEqual(len(self.client.get("/projects/list/").context["page"]), 12)
        self.assertEqual(list(self.client.get("/projects/list/?page=2").context["page"]), [self.meeting])

    def test_accounts(self):
        self.client.logout()
        data = {"name": "Марк", "surname": "Левин", "email": "Mark@example.com", "password": "First-secret44"}
        self.assertRedirects(self.client.post("/users/register/", data), "/users/login/")
        self.assertTrue(self.client.post("/users/register/", data).context["form"].errors)
        self.assertRedirects(self.client.post("/users/login/", data), "/projects/list/")
        mark = User.objects.get(email="mark@example.com")
        self.assertTrue(mark.avatar)
        self.assertContains(self.client.get(f"/users/{mark.id}/"), "Марк")
        data["phone"] = "89161234567"
        self.assertEqual(self.client.post("/users/edit-profile/", data).status_code, 302)
        self.client.force_login(self.anna)
        data.update(phone="+79161234567", github_url="https://github.com.example.org/")
        errors = self.client.post("/users/edit-profile/", data).context["form"].errors
        self.assertIn("phone", errors)
        self.assertIn("github_url", errors)
        self.anna.is_active = False
        self.anna.save()
        self.assertEqual(self.client.get("/users/edit-profile/").status_code, 302)
