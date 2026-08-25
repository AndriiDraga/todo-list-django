from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from todo.models import Task, Tag


class Command(BaseCommand):
    help = "Populates the database with sample tasks and tags"

    def handle(self, *args, **options):
        Task.objects.all().delete()
        Tag.objects.all().delete()

        tag_names = ["home", "work", "shop", "urgent", "personal"]
        tags = {name: Tag.objects.create(name=name) for name in tag_names}

        now = timezone.now()

        tasks_data = [
            {
                "content": "Buy 3 carrots and 1 pineapple",
                "is_done": False,
                "deadline": None,
                "tags": [tags["shop"]],
            },
            {
                "content": "Prepare presentation for client meeting",
                "is_done": False,
                "deadline": now + timedelta(days=2),
                "tags": [tags["work"], tags["urgent"]],
            },
            {
                "content": "Clean windows",
                "is_done": True,
                "deadline": now - timedelta(days=1),
                "tags": [tags["home"], tags["shop"]],
            },
            {
                "content": "Complete project",
                "is_done": True,
                "deadline": now + timedelta(hours=5),
                "tags": [tags["work"]],
            },
            {
                "content": "Call the dentist",
                "is_done": False,
                "deadline": None,
                "tags": [tags["personal"]],
            },
        ]

        for data in tasks_data:
            task = Task.objects.create(
                content=data["content"],
                is_done=data["is_done"],
                deadline=data["deadline"],
            )
            task.tags.set(data["tags"])

        self.stdout.write(
            self.style.SUCCESS(
                f"Created {len(tags)} tags and {len(tasks_data)} tasks."
            )
        )
