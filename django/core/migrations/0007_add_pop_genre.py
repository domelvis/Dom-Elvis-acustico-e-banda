from django.db import migrations


def add_pop_genre(apps, schema_editor):
    SongGenre = apps.get_model("core", "SongGenre")
    if (
        not SongGenre.objects.filter(name="Pop").exists()
        and not SongGenre.objects.filter(slug="pop").exists()
    ):
        SongGenre.objects.create(name="Pop", slug="pop", sort_order=7)


class Migration(migrations.Migration):
    dependencies = [("core", "0006_add_song_genres")]

    operations = [
        migrations.RunPython(add_pop_genre, migrations.RunPython.noop),
    ]
