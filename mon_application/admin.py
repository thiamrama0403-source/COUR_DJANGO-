from django.contrib import admin

from mon_application.models import Categorie, Etablissement, Commune

# Register your models here.

admin.site.register(Categorie)
admin.site.register(Etablissement)
admin.site.register(Commune)