"""Les plans vendent des emails d'alertes, plus des crédits : l'ouverture des annonces est libre."""

from django.db import migrations, models


def emails(apps, schema_editor):
    db = schema_editor.connection.alias
    Plan = apps.get_model("offres", "Plan")
    Plan.objects.using(db).filter(par_jour=True).update(emails=1)
    Plan.objects.using(db).filter(par_jour=False).update(emails=10)
    # Un lot entame garde un lot complet d'emails : plus simple et en faveur du client.
    Abonnement = apps.get_model("offres", "Abonnement")
    for a in Abonnement.objects.using(db).filter(emails_restants__gt=0).select_related("plan"):
        a.emails_restants = 0 if a.plan.par_jour else a.plan.emails
        a.save(update_fields=["emails_restants"])
    apps.get_model("offres", "Parametres").objects.using(db).update(emails_gratuits=3)


class Migration(migrations.Migration):

    dependencies = [("offres", "0028_plan_annuel_usd")]

    operations = [
        migrations.RenameField("plan", "credits", "emails"),
        migrations.AlterField("plan", "emails", models.PositiveIntegerField(
            "emails du lot", default=1, help_text="Lot seulement : ignoré pour un plan par jour.")),
        migrations.AlterField("plan", "par_jour", models.BooleanField(
            "un email par jour", default=False,
            help_text="Coché : un email par jour pendant la durée. Décoché : un lot d'emails, sans date limite.")),
        migrations.AlterField("plan", "duree_jours", models.PositiveSmallIntegerField(
            "durée (jours)", null=True, blank=True,
            help_text="30 : un mois calendaire (28 à 31 jours). Vide : sans fin (lot utilisé jusqu'à épuisement).")),
        migrations.RemoveField("plan", "alertes_par_semaine"),
        migrations.RemoveField("abonnement", "credits_jour"),
        migrations.RenameField("abonnement", "credits_restants", "emails_restants"),
        migrations.AlterField("abonnement", "emails_restants",
                              models.PositiveIntegerField("emails du lot restants", default=0)),
        migrations.RenameField("parametres", "alertes_sans_abonnement", "emails_gratuits"),
        migrations.AlterField("parametres", "emails_gratuits", models.PositiveSmallIntegerField(
            "emails d'essai offerts", default=3,
            help_text="Emails du jour offerts à chaque compte, avant tout abonnement.")),
        migrations.AddField("preferences", "emails_gratuits_envoyes",
                            models.PositiveSmallIntegerField(default=0, editable=False)),
        migrations.RunPython(emails, migrations.RunPython.noop),
    ]
