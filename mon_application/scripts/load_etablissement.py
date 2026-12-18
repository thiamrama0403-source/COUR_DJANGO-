from mon_application.models import Etablissement,Categorie
from django.contrib.gis.utils import LayerMapping
from pathlib import Path


layer_mapping = {
    "nom":"DESIGNATIO",
    "categorie" : {"nom":"DESCRIPTIF"},
    "geom":"POINT",
    "commune":{"nom":"CCRCA"},

}
sante_shp = Path(__file__).parent/ 'data' / 'Sante_thies' / 'sante_thies.shp' 
def run():

    #Creer les categories d'etablissement si elles n'existe op 
    Categories = ['Hôpital privé' , 'Hôpital public','Centre médico social','Poste de santé', 'Centre de santé']
    for category in Categories:
         Categorie.objects.get_or_create(nom=category)


   
    # charger les donn"eetablissement avec leurs categorie et les coordonné 
    print('Chargement des etablissements de santé ...')
    LayerMapping(Etablissement, sante_shp, layer_mapping,transform=True).save(strict=False)