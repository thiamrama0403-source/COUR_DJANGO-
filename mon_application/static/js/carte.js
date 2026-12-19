const getColorByType = (type) => {
  const colors = {
    "H\u00f4pital priv\u00e9": "#e92525",
    "H\u00f4pital public": "#e92525",
    "Centre de sant\u00e9": "#247bcc",
    "Poste de sant\u00e9": "#1cdd46",
    "Centre m\u00e9dico social": "#9E9E9E"
  };
  const key = (type || "").trim();
  return colors[key] || "#2b4d63";
};

const styleFunction = (feature) => {
  return {
    radius: 8,
    fillColor: getColorByType(feature.properties.categorie),
    color: "#ffffff",
    weight: 2,
    opacity: 1,
    fillOpacity: 0.9
  };
};

function ajouterLegende(map) {
  const legend = L.control({ position: "bottomright" });
  legend.onAdd = function () {
    const div = L.DomUtil.create("div", "info legend");
    const types = ["H\u00f4pital priv\u00e9", "H\u00f4pital public", "Centre de sant\u00e9", "Poste de sant\u00e9", "Centre m\u00e9dico social"];
    div.innerHTML = "<strong>L\u00e9gende</strong>";
    types.forEach(function (type) {
      div.innerHTML +=
        '<div style="display:flex;align-items:center;gap:8px;margin:4px 0;">' +
        '<span style="display:inline-block;width:14px;height:14px;border-radius:50%;background:' +
        getColorByType(type) + ';border:2px solid #fff;box-shadow:0 0 0 1px rgba(0,0,0,.25)"></span>' +
        '<span>' + type + '</span></div>';
    });
    return div;
  };
  legend.addTo(map);
}

window.addEventListener("map:init", function (e) {
  const map = e.detail.map;
  const lc = map.layerscontrol;

  Promise.all([
    fetch("/mon_application/api/communes/").then(r => r.json()),
    fetch("/mon_application/api/etablissements/").then(r => r.json())
  ]).then(function (results) {
    const communesData = results[0];
    const etablissementsData = results[1];

    const communesLayer = L.geoJSON(communesData, {
      style: { color: "#087F8C", weight: 2, fillColor: "#087F8C", fillOpacity: 0.08 },
      onEachFeature: function (feature, layer) {
        const nom = (feature.properties && feature.properties.nom) || "Commune";
        layer.bindPopup("<b>" + nom + "</b>");
      }
    }).addTo(map);

    const etablissementsLayer = L.geoJSON(etablissementsData, {
      pointToLayer: function (feature, latlng) {
        return L.circleMarker(latlng, styleFunction(feature));
      },
      onEachFeature: function (feature, layer) {
        const p = feature.properties || {};
        const nom = p.nom || "Etablissement";
        const type = p.categorie || "Non renseigne";
        const commune = p.commune || "Non renseigne";
        layer.bindPopup(
          "<b>" + nom + "</b><br>" +
          "Type : " + type + "<br>" +
          "Commune : " + commune
        );
        layer.bindTooltip(nom);
      }
    }).addTo(map);

    if (lc) {
      lc.addOverlay(communesLayer, "Communes");
      lc.addOverlay(etablissementsLayer, "Etablissements");
    } else {
      L.control.layers(null, { "Communes": communesLayer, "Etablissements": etablissementsLayer }, { collapsed: false }).addTo(map);
    }

    const bounds = L.latLngBounds([]);
    if (communesLayer.getLayers().length) bounds.extend(communesLayer.getBounds());
    etablissementsLayer.eachLayer(function (l) { if (l.getLatLng) bounds.extend(l.getLatLng()); });
    if (bounds.isValid()) map.fitBounds(bounds.pad(0.08));

    ajouterLegende(map);
  }).catch(function (err) {
    console.error("Erreur chargement donnees carte:", err);
  });
});
