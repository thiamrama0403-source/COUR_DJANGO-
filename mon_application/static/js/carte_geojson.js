const carteExtraPoints = {
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "properties": { "nom": "Biblioth\u00d4que " },
      "geometry": { "type": "Point", "coordinates": [-16.9637237, 14.7912016] }
    },
    {
      "type": "Feature",
      "properties": { "nom": "UFR SET" },
      "geometry": { "type": "Point", "coordinates": [-16.9623565, 14.7936063] }
    },
    {
      "type": "Feature",
      "properties": { "nom": "UFR SES" },
      "geometry": { "type": "Point", "coordinates": [-16.9621602, 14.7916435] }
    },
    {
      "type": "Feature",
      "properties": { "nom": "UFR SI" },
      "geometry": { "type": "Point", "coordinates": [-16.9616894, 14.7908002] }
    },
    {
      "type": "Feature",
      "properties": { "nom": "Rectorat" },
      "geometry": { "type": "Point", "coordinates": [-16.9601059, 14.7914641] }
    }
  ]
};

function afficherPointsGeoJSON(map) {
  const layer = L.geoJSON(carteExtraPoints, {
    pointToLayer: function (feature, latlng) {
      return L.marker(latlng);
    },
    onEachFeature: function (feature, layer) {
      const nom = (feature.properties && feature.properties.nom) || "Point";
      layer.bindPopup("<b>" + nom + "</b>");
      layer.bindTooltip(nom);
    }
  }).addTo(map);

  return layer;
}

window.addEventListener("map:init", function (e) {
  const map = e.detail.map;
  afficherPointsGeoJSON(map);
});
