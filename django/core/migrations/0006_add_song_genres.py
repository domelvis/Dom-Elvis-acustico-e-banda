from django.db import migrations


GENRES = [
    ("Reggae", "reggae", 4),
    ("Sertanejo", "sertanejo", 5),
    ("Rock Nacional", "rock-nacional", 6),
]


def add_song_genres(apps, schema_editor):
    SongGenre = apps.get_model("core", "SongGenre")
    for name, slug, sort_order in GENRES:
        if (
            not SongGenre.objects.filter(name=name).exists()
            and not SongGenre.objects.filter(slug=slug).exists()
        ):
            SongGenre.objects.create(
                name=name,
                slug=slug,
                sort_order=sort_order,
            )


class Migration(migrations.Migration):
    dependencies = [("core", "0005_alter_event_venue")]

    operations = [
        migrations.RunPython(add_song_genres, migrations.RunPython.noop),
    ]
