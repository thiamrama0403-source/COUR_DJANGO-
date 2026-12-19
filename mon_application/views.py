from django.shortcuts import render, redirect
from django.urls import reverse
import json

from mon_application.models import Etablissement, Commune, Categorie
from .forms import EtablissementForm, EtablissementModelForm



# Create your views here.
def etablissement_list(request):
    etablissements = Etablissement.objects.all()
    return render(request, 'etablissement_list.html', {'etablissements': etablissements})

def detail_etablissement(request, id):
    etablissement = Etablissement.objects.get(id=id)
    context = {
        'etablissement': etablissement
    }
    return render(request, 'detail_etablissement.html', context)


def Home(request):
    return  render(request, 'Home.html')



#def creer_etablissement(request):
    if request.method == 'POST':
        form = EtablissementMForm(request.POST)
        if form.is_valid():
            nom = form.cleaned_data['nom']
            categorie = form.cleaned_data['categorie']
            etablissement = Etablissement(nom=nom, categorie=categorie)
            etablissement.save()
            return redirect('etablissement_list')
    else:
        form = EtablissementForm()
    return render(request,'creer_etablissement.html',{'form':form})

def creer_etablissement(request):
    if request.method == 'POST':
        form = EtablissementModelForm(request.POST)
        if form.is_valid():

            
            etablissement = form.save()
            return redirect('etablissement_list')
    else:
        form = EtablissementModelForm()
    return render(request,'creer_etablissement.html',{'form':form})


def carte(request):
    communes = Commune.objects.exclude(poly__isnull=True)
    etablissements = (
        Etablissement.objects.select_related('categorie', 'commune')
        .exclude(geom__isnull=True)
    )
    categories = Categorie.objects.all().order_by('nom')

    communes_geojson = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "geometry": json.loads(c.poly.geojson),
                "properties": {
                    "id": c.id,
                    "nom": c.nom,
                },
            }
            for c in communes
        ],
    }

    etablissements_geojson = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "geometry": json.loads(e.geom.geojson),
                "properties": {
                    "id": e.id,
                    "nom": e.nom,
                    "categorie": e.categorie.nom if e.categorie_id else "Non renseignée",
                    "categorie_id": e.categorie_id,
                    "commune": e.commune.nom if e.commune_id else "Non renseignée",
                    "detail_url": reverse("detail_etablissement", args=[e.id]),
                },
            }
            for e in etablissements
        ],
    }

    context = {
        "communes_geojson": communes_geojson,
        "etablissements_geojson": etablissements_geojson,
        "categories": categories,
        "nb_etablissements": etablissements.count(),
        "nb_communes": communes.count(),
    }
    return render(request, "carte.html", context)

