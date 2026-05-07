document.getElementById('searchForm').onsubmit = function(e) {
  e.preventDefault();

  var marca         = document.getElementById('marca').value;
  var modello       = document.getElementById('modello').value;
  var alimentazione = document.getElementById('alimentazione').value;
  var colore        = document.getElementById('colore').value;

  var params = 'marca=' + encodeURIComponent(marca) +
               '&modello=' + encodeURIComponent(modello) +
               '&alimentazione=' + encodeURIComponent(alimentazione) +
               '&colore=' + encodeURIComponent(colore);

  var xhr = new XMLHttpRequest();
  xhr.open('GET', '/cerca?' + params, true);

  xhr.onreadystatechange = function() {
    if (xhr.readyState === 4) {
      if (xhr.status === 200) {
        var cars = JSON.parse(xhr.responseText);
        renderResults(cars);
      } else {
        document.getElementById('results').innerHTML =
          '<p class="error">Errore nella richiesta al server.</p>';
      }
    }
  };

  xhr.send();
};

function renderResults(cars) {
  var container = document.getElementById('results');

  if (cars.length === 0) {
    container.innerHTML = '<p class="no-results">Nessuna auto trovata con i criteri selezionati.</p>';
    return;
  }

  var html = '<h2>Risultati (' + cars.length + ')</h2>';
  html += '<table>';
  html += '<thead><tr>' +
            '<th>Immagine</th>' +
            '<th>Marca</th>' +
            '<th>Modello</th>' +
            '<th>Alimentazione</th>' +
            '<th>Colore</th>' +
          '</tr></thead>';
  html += '<tbody>';

  for (var i = 0; i < cars.length; i++) {
    var car = cars[i];
    html += '<tr>';
    html += '<td><img src="' + car.immagine + '" alt="' + car.marca + ' ' + car.modello + '" /></td>';
    html += '<td>' + capitalize(car.marca) + '</td>';
    html += '<td>' + capitalize(car.modello) + '</td>';
    html += '<td>' + capitalize(car.alimentazione) + '</td>';
    html += '<td>' + capitalize(car.colore) + '</td>';
    html += '</tr>';
  }

  html += '</tbody></table>';
  container.innerHTML = html;
}

function capitalize(str) {
  if (!str) return '';
  return str.charAt(0).toUpperCase() + str.slice(1);
}
