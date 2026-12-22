from django.db import models
from django.db.models import F, Q

# Create your models here.
class Auteur(models.Model):
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    date_naissance = models.DateField(null=True, blank=True)
    nationalite = models.CharField(max_length=50)

    def _str_(self):
        return f"{self.prenom} {self.nom}"

class Categorie(models.Model):
    nom = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def _str_(self):
        return self.nom

class Livre(models.Model):
    titre = models.CharField(max_length=200)
    isbn = models.CharField(max_length=13, unique=True)  # ISBN-13 sans tirets
    date_publication = models.DateField()
    nombre_pages = models.PositiveIntegerField()
    prix = models.DecimalField(max_digits=10, decimal_places=2)
    disponible = models.BooleanField(default=True)
    auteur = models.ForeignKey(Auteur, on_delete=models.PROTECT, related_name="livres")
    categorie = models.ForeignKey(Categorie, on_delete=models.PROTECT, related_name="livres")

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(prix__gte=0), name="livre_prix_positif"),
        ]

    def _str_(self):
        return self.titre


class Lecteur(models.Model):
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    telephone = models.CharField(max_length=20)
    date_inscription = models.DateField(auto_now_add=True)

    def _str_(self):
        return f"{self.prenom} {self.nom}"

class Emprunt(models.Model):
    class Statut(models.TextChoices):
        EN_COURS = "en_cours", "En cours"
        TERMINE = "termine", "Terminé"
        EN_RETARD = "en_retard", "En retard"

    lecteur = models.ForeignKey(Lecteur, on_delete=models.PROTECT, related_name="emprunts")
    livres = models.ManyToManyField(Livre, related_name="emprunts")
    date_emprunt = models.DateField(auto_now_add=True)
    date_retour_prevue = models.DateField()
    date_retour_effective = models.DateField(null=True, blank=True)
    statut = models.CharField(max_length=10, choices=Statut.choices, default=Statut.EN_COURS)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(statut__in=["en_cours", "termine", "en_retard"]),
                name="emprunt_statut_valide",
            ),
            models.CheckConstraint(
                condition=Q(date_retour_prevue__gte=F("date_emprunt")),
                name="emprunt_retour_prevue_apres_emprunt",
            ),
            models.CheckConstraint(
                condition=Q(date_retour_effective__isnull=True)
                | Q(date_retour_effective__gte=F("date_emprunt")),
                name="emprunt_retour_effectif_apres_emprunt",
            ),
        ]

    def _str_(self):
        return f"Emprunt #{self.pk} – {self.lecteur}"
