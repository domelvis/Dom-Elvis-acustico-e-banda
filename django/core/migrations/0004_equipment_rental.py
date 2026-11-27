from django.db import migrations, models


EQUIPMENT_ITEMS = [
    (
        "Mackie Thump 15",
        "speakers",
        "Mackie",
        "Caixa de 15 polegadas para sonorização de eventos.",
    ),
    (
        "Mesa digital XR",
        "mixers",
        "",
        "Mesa digital para controle e mixagem de áudio.",
    ),
    (
        "Mesa analógica Yamaha",
        "mixers",
        "Yamaha",
        "Mesa analógica para operação de som ao vivo.",
    ),
    ("Microfone Shure", "microphones", "Shure", "Microfone para voz e apresentações."),
    (
        "Microfone Sennheiser",
        "microphones",
        "Sennheiser",
        "Microfone para voz e apresentações.",
    ),
    (
        "Multicabo 20 vias",
        "cables",
        "",
        "Multicabo de 20 vias para ligação de palco e mesa.",
    ),
    ("Cabo XLR", "cables", "", "Cabos XLR para conexões de áudio."),
    ("Cabo P10", "cables", "", "Cabos P10 para instrumentos e conexões de áudio."),
    (
        "Fender Deluxe 40",
        "amplifiers",
        "Fender",
        "Amplificador Fender Deluxe 40.",
    ),
    (
        "Fender Ultimate Chorus 2x12",
        "amplifiers",
        "Fender",
        "Amplificador Fender Ultimate Chorus com configuração 2x12.",
    ),
    ("Violão Yamaha", "guitars", "Yamaha", "Violão Yamaha."),
    ("Violão Cort", "guitars", "Cort", "Violão Cort."),
    ("Violão Eagle 12 cordas", "guitars", "Eagle", "Violão Eagle de 12 cordas."),
    ("Violão Eagle 6 cordas", "guitars", "Eagle", "Violão Eagle de 6 cordas."),
]


def seed_equipment(apps, schema_editor):
    Equipment = apps.get_model("core", "Equipment")
    for sort_order, (name, category, brand, description) in enumerate(EQUIPMENT_ITEMS):
        Equipment.objects.get_or_create(
            name=name,
            category=category,
            defaults={
                "brand": brand,
                "description": description,
                "active": True,
                "sort_order": sort_order,
            },
        )


class Migration(migrations.Migration):
    dependencies = [("core", "0003_validate_rider_pdf")]

    operations = [
        migrations.CreateModel(
            name="Equipment",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("name", models.CharField(max_length=160, verbose_name="equipamento")),
                (
                    "category",
                    models.CharField(
                        choices=[
                            ("speakers", "Caixas de som"),
                            ("mixers", "Mesas de som"),
                            ("microphones", "Microfones"),
                            ("cables", "Cabos e conexões"),
                            ("amplifiers", "Amplificadores"),
                            ("guitars", "Violões"),
                        ],
                        max_length=20,
                        verbose_name="categoria",
                    ),
                ),
                ("brand", models.CharField(blank=True, max_length=80, verbose_name="marca")),
                (
                    "description",
                    models.CharField(blank=True, max_length=300, verbose_name="descrição"),
                ),
                (
                    "active",
                    models.BooleanField(default=True, verbose_name="disponível para locação"),
                ),
                (
                    "sort_order",
                    models.PositiveSmallIntegerField(default=0, verbose_name="ordem"),
                ),
            ],
            options={
                "verbose_name": "equipamento para locação",
                "verbose_name_plural": "equipamentos para locação",
                "ordering": ["category", "sort_order", "name"],
            },
        ),
        migrations.RunPython(seed_equipment, migrations.RunPython.noop),
    ]
