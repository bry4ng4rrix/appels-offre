from decimal import Decimal

import django.core.validators
from django.db import migrations, models


def rendre_annuel(apps, schema_editor):
    Plan = apps.get_model("offres", "Plan")
    Plan.objects.using(schema_editor.connection.alias).filter(nom="Deux mois").update(
        nom="Annuel",
        prix=Decimal("99.00"),
        duree_jours=365,
    )


def restaurer_plan_deux_mois(apps, schema_editor):
    Plan = apps.get_model("offres", "Plan")
    Plan.objects.using(schema_editor.connection.alias).filter(nom="Annuel", duree_jours=365).update(
        nom="Deux mois",
        prix=Decimal("21.00"),
        duree_jours=60,
    )


class Migration(migrations.Migration):

    dependencies = [
        ("offres", "0027_resumes_ia"),
    ]

    operations = [
        migrations.AlterField(
            model_name="plan",
            name="prix",
            field=models.DecimalField(
                decimal_places=2,
                max_digits=8,
                validators=[django.core.validators.MinValueValidator(0)],
                verbose_name="prix ($)",
            ),
        ),
        migrations.RunPython(rendre_annuel, restaurer_plan_deux_mois),
    ]
