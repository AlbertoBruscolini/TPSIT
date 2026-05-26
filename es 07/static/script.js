const form = document.getElementById("calcForm");
const resultBox = document.getElementById("resultBox");

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const formData = new FormData(form);
  const payload = {
    operation: formData.get("operation"),
    intA: formData.get("intA"),
    intB: formData.get("intB"),
  };

  resultBox.textContent = "Calcolo in corso...";

  try {
    const response = await fetch("/api/calc", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    const data = await response.json();
    if (!response.ok) {
      resultBox.textContent = `Errore: ${data.error || "Richiesta fallita."}`;
      return;
    }

    resultBox.innerHTML = `
      <p><strong>Operazione:</strong> ${data.operation}</p>
      <p><strong>Valore A:</strong> ${data.intA}</p>
      <p><strong>Valore B:</strong> ${data.intB}</p>
      <p><strong>Risultato:</strong> ${data.result}</p>
    `;
  } catch (error) {
    resultBox.textContent = `Errore di rete: ${error.message}`;
  }
});
