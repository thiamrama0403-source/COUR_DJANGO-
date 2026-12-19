from django.shortcuts import render, redirect
from django.urls import reverse
from django.http import JsonResponse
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
    return render(request, 'Home.html')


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
    return render(request, 'creer_etablissement.html', {'form': form})


def carte(request):
    return render(request, "carte.html")


def api_etablissements(request):
    etablissements = (
        Etablissement.objects.select_related("categorie", "commune")
        .exclude(geom__isnull=True)
    )
    data = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "geometry": json.loads(e.geom.geojson),
                "properties": {
                    "id": e.id,
                    "nom": e.nom,
                    "categorie": e.categorie.nom if e.categorie_id else "Non renseigne",
                    "commune": e.commune.nom if e.commune_id else "Non renseigne",
                },
            }
            for e in etablissements
        ],
    }
    return JsonResponse(data)


def api_communes(request):
    communes = Commune.objects.exclude(poly__isnull=True)
    data = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "geometry": json.loads(c.poly.geojson),
                "properties": {"id": c.id, "nom": c.nom},
            }
            for c in communes
        ],
    }
    return JsonResponse(data)
