from django.db import migrations


VIDEOS = [
    (
        "Performance ao vivo 1",
        "https://www.youtube.com/watch?v=VSzq860Hl1M",
        1,
    ),
    (
        "Performance ao vivo 2",
        "https://www.youtube.com/watch?v=9439d2rCGWw",
        2,
    ),
]


def add_youtube_performances(apps, schema_editor):
    MediaItem = apps.get_model("core", "MediaItem")
    for title, url, sort_order in VIDEOS:
        MediaItem.objects.get_or_create(
            url=url,
            defaults={
                "title": title,
                "kind": "youtube",
                "active": True,
                "sort_order": sort_order,
            },
        )


class Migration(migrations.Migration):
    dependencies = [("core", "0007_add_pop_genre")]

    operations = [
        migrations.RunPython(
            add_youtube_performances,
            migrations.RunPython.noop,
        ),
    ]
