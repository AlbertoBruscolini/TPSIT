const isoCodeSelect = document.getElementById("isoCode");
const serviceSelect = document.getElementById("service");
const countryForm = document.getElementById("countryForm");
const countriesList = document.getElementById("countriesList");
const resultBox = document.getElementById("resultBox");
const refreshBtn = document.getElementById("refreshBtn");

function setResult(html) {
  resultBox.innerHTML = html;
}

function renderCountries(countries) {
  isoCodeSelect.innerHTML = '<option value="">Seleziona un paese</option>';
  countriesList.innerHTML = "";

  countries.forEach((country) => {
    const option = document.createElement("option");
    option.value = country.iso_code;
    option.textContent = `${country.iso_code} - ${country.name}`;
    isoCodeSelect.appendChild(option);

    const item = document.createElement("li");
    item.innerHTML = `<span class="country-code">${country.iso_code}</span> ${country.name}`;
    countriesList.appendChild(item);
  });
}

async function loadCountries(refresh = false) {
  setResult('<p class="muted">Carico la lista dei paesi...</p>');

  try {
    const response = await fetch(`/api/countries${refresh ? "?refresh=1" : ""}`);
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Errore nel caricamento.");
    }

    renderCountries(data);
    setResult('<p class="muted">Lista caricata. Ora puoi inviare una richiesta.</p>');
  } catch (error) {
    setResult(`<p class="error">${error.message}</p>`);
    isoCodeSelect.innerHTML = '<option value="">Lista non disponibile</option>';
    countriesList.innerHTML = "";
  }
}

function renderFullInfo(info) {
  const languages = info.languages.length
    ? `<ul>${info.languages
        .map((language) => `<li>${language.iso_code} - ${language.name}</li>`)
        .join("")}</ul>`
    : "<p>Nessuna lingua disponibile.</p>";

  const flag = info.flag_url
    ? `<p><img class="flag" src="${info.flag_url}" alt="Bandiera di ${info.name}" /></p>`
    : "";

  return `
    <div class="result-card">
      <h3>${info.name} (${info.iso_code})</h3>
      <p><strong>Capitale:</strong> ${info.capital_city || "N/D"}</p>
      <p><strong>Prefisso internazionale:</strong> ${info.phone_code || "N/D"}</p>
      <p><strong>Continente:</strong> ${info.continent_code || "N/D"}</p>
      <p><strong>Valuta:</strong> ${info.currency_iso_code || "N/D"}</p>
      ${flag}
      <div>
        <strong>Lingue:</strong>
        ${languages}
      </div>
    </div>
  `;
}

function renderSimpleResult(service, isoCode, result) {
  const labels = {
    capital: "Capitale",
    phone: "Prefisso internazionale",
  };

  return `
    <div class="result-card">
      <h3>${isoCode}</h3>
      <p><strong>${labels[service]}:</strong> ${result || "Nessun dato disponibile."}</p>
    </div>
  `;
}

countryForm.addEventListener("submit", async (event) => {
  event.preventDefault();

  const iso_code = isoCodeSelect.value;
  const service = serviceSelect.value;

  if (!iso_code) {
    setResult('<p class="error">Seleziona un codice ISO prima di inviare la richiesta.</p>');
    return;
  }

  setResult('<p class="muted">Richiesta in corso...</p>');

  try {
    const response = await fetch("/api/query", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ iso_code, service }),
    });
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Errore nella richiesta.");
    }

    if (service === "full") {
      setResult(renderFullInfo(data.result));
      return;
    }

    setResult(renderSimpleResult(service, data.iso_code, data.result));
  } catch (error) {
    setResult(`<p class="error">${error.message}</p>`);
  }
});

refreshBtn.addEventListener("click", () => {
  loadCountries(true);
});

loadCountries();
