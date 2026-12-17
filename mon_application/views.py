from django.shortcuts import render
from mon_application.models import Etablissement
from .forms import EtablissementForm ,EtablissementModelForm
from django.shortcuts import redirect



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

