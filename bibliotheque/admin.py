from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Auteur, Categorie, Livre, Lecteur, Emprunt

admin.site.register([Auteur, Categorie, Livre, Lecteur, Emprunt])
