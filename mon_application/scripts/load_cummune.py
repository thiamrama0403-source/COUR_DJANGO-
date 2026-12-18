from mon_application.models import Commune
from django.contrib.gis.utils import LayerMapping
from pathlib import Path


layer_mapping = {
    "nom":"NOM_COMM",
    "poly":"polygon"
    

}
commune_shp = Path(__file__).parent/ 'data' / 'Com_dept_Thies' / 'Limites_communes_thies.shp' 
def run(verbose=True):
    print('chargement cOmmune .... ')
    lm_cmmune = LayerMapping(Commune, commune_shp, layer_mapping, transform=True)
    lm_cmmune.save(strict=False, verbose=verbose)

    
    # charger les donn"eetablissement avec leurs categorie et les coordonné 
    print('Chargement des commune effectif\n **** ')
