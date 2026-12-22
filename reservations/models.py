from django.core.validators import RegexValidator
from django.db import models
from django.urls import reverse


class Categorie(models.Model):
    nom = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(unique=True)

    class Meta:
        ordering = ["nom"]
        verbose_name = "catégorie"

    def __str__(self):
        return self.nom


class Materiel(models.Model):
    class Etat(models.TextChoices):
        EN_SERVICE = "en_service", "En service"
        MAINTENANCE = "maintenance", "En maintenance"
        RETIRE = "retire", "Retiré"

    reference = models.CharField(
        "référence",
        max_length=8,
        unique=True,
        validators=[
            RegexValidator(
                r"^[A-Z]{3}-[0-9]{4}$",
                "La référence doit être au format ABC-1234.",
            )
        ],
    )
    nom = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    categorie = models.ForeignKey(
        Categorie,
        on_delete=models.PROTECT,
        related_name="materiels",
        verbose_name="catégorie",
    )
    etat = models.CharField(
        "état", max_length=20, choices=Etat, default=Etat.EN_SERVICE
    )

    class Meta:
        ordering = ["nom", "reference"]
        verbose_name = "matériel"

    def __str__(self):
        return f"{self.nom} ({self.reference})"

    def get_absolute_url(self):
        return reverse("reservations:materiel", args=[self.reference])
