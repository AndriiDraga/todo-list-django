from django.test import TestCase
from django.urls import reverse

from todo.models import Task, Tag


class TagModelTest(TestCase):
    def test_create_tag_and_str(self):
        tag = Tag.objects.create(name="urgent")
        self.assertEqual(tag.name, "urgent")
        self.assertEqual(str(tag), "urgent")


class TaskModelTest(TestCase):
    def test_create_task_with_defaults(self):
        task = Task.objects.create(content="Buy milk")
        self.assertEqual(task.content, "Buy milk")
        self.assertFalse(task.is_done)
        self.assertIsNone(task.deadline)
        self.assertIsNotNone(task.create_at)
        self.assertEqual(str(task), "Buy milk")

    def test_task_tags_relation(self):
        tag = Tag.objects.create(name="home")
        task = Task.objects.create(content="Clean windows")
        task.tags.add(tag)
        self.assertIn(tag, task.tags.all())
        self.assertIn(task, tag.tasks.all())


class TaskListViewTest(TestCase):
    def setUp(self):
        self.url = reverse("todo:home")

    def test_list_view_renders(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "todo/task_list.html")

    def test_not_done_tasks_come_before_done_tasks(self):
        Task.objects.create(content="Done task", is_done=True)
        Task.objects.create(content="Not done task", is_done=False)

        response = self.client.get(self.url)
        tasks = list(response.context["tasks"])

        self.assertFalse(tasks[0].is_done)
        self.assertTrue(tasks[1].is_done)

    def test_newest_tasks_first_within_same_status(self):
        older = Task.objects.create(content="Older task", is_done=False)
        newer = Task.objects.create(content="Newer task", is_done=False)

        response = self.client.get(self.url)
        tasks = list(response.context["tasks"])

        self.assertEqual(tasks[0], newer)
        self.assertEqual(tasks[1], older)


class TaskCreateViewTest(TestCase):
    def test_get_renders_form(self):
        response = self.client.get(reverse("todo:task_create"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "todo/task_form.html")

    def test_post_creates_task_and_redirects(self):
        response = self.client.post(
            reverse("todo:task_create"),
            {"content": "New task", "is_done": False, "tags": []},
        )
        self.assertRedirects(response, reverse("todo:home"))
        self.assertEqual(Task.objects.count(), 1)
        self.assertEqual(Task.objects.first().content, "New task")


class TaskUpdateViewTest(TestCase):
    def setUp(self):
        self.task = Task.objects.create(content="Original content")
        self.url = reverse("todo:task_update", args=[self.task.pk])

    def test_get_renders_form(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "todo/task_form.html")

    def test_post_updates_task_and_redirects(self):
        response = self.client.post(
            self.url,
            {"content": "Updated content", "is_done": True, "tags": []},
        )
        self.assertRedirects(response, reverse("todo:home"))
        self.task.refresh_from_db()
        self.assertEqual(self.task.content, "Updated content")
        self.assertTrue(self.task.is_done)


class TaskDeleteViewTest(TestCase):
    def setUp(self):
        self.task = Task.objects.create(content="To be deleted")
        self.url = reverse("todo:task_delete", args=[self.task.pk])

    def test_get_renders_confirm_page(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "todo/task_confirm_delete.html")

    def test_post_deletes_task_and_redirects(self):
        response = self.client.post(self.url)
        self.assertRedirects(response, reverse("todo:home"))
        self.assertEqual(Task.objects.count(), 0)


class ToggleTaskStatusViewTest(TestCase):
    def setUp(self):
        self.task = Task.objects.create(content="Toggle me", is_done=False)
        self.url = reverse("todo:task_toggle", args=[self.task.pk])

    def test_post_toggles_status_and_redirects(self):
        response = self.client.post(self.url)
        self.assertRedirects(response, reverse("todo:home"))
        self.task.refresh_from_db()
        self.assertTrue(self.task.is_done)

    def test_post_toggles_back_to_false(self):
        self.task.is_done = True
        self.task.save()
        self.client.post(self.url)
        self.task.refresh_from_db()
        self.assertFalse(self.task.is_done)

    def test_get_is_not_allowed(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 405)


class TagListViewTest(TestCase):
    def setUp(self):
        self.url = reverse("todo:tag_list")

    def test_list_view_renders(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "todo/tag_list.html")

    def test_lists_existing_tags(self):
        Tag.objects.create(name="work")
        Tag.objects.create(name="home")
        response = self.client.get(self.url)
        self.assertEqual(len(response.context["tags"]), 2)


class TagCreateViewTest(TestCase):
    def test_get_renders_form(self):
        response = self.client.get(reverse("todo:tag_create"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "todo/tag_form.html")

    def test_post_creates_tag_and_redirects(self):
        response = self.client.post(reverse("todo:tag_create"), {"name": "urgent"})
        self.assertRedirects(response, reverse("todo:tag_list"))
        self.assertEqual(Tag.objects.count(), 1)
        self.assertEqual(Tag.objects.first().name, "urgent")


class TagUpdateViewTest(TestCase):
    def setUp(self):
        self.tag = Tag.objects.create(name="old-name")
        self.url = reverse("todo:tag_update", args=[self.tag.pk])

    def test_get_renders_form(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "todo/tag_form.html")

    def test_post_updates_tag_and_redirects(self):
        response = self.client.post(self.url, {"name": "new-name"})
        self.assertRedirects(response, reverse("todo:tag_list"))
        self.tag.refresh_from_db()
        self.assertEqual(self.tag.name, "new-name")


class TagDeleteViewTest(TestCase):
    def setUp(self):
        self.tag = Tag.objects.create(name="to-delete")
        self.url = reverse("todo:tag_delete", args=[self.tag.pk])

    def test_get_renders_confirm_page(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "todo/tag_confirm_delete.html")

    def test_post_deletes_tag_and_redirects(self):
        response = self.client.post(self.url)
        self.assertRedirects(response, reverse("todo:tag_list"))
        self.assertEqual(Tag.objects.count(), 0)