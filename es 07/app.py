from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

import requests
from flask import Flask, jsonify, render_template, request

SOAP_ENDPOINT = "http://www.dneonline.com/calculator.asmx"
SOAP_ENV_NS = "http://schemas.xmlsoap.org/soap/envelope/"
SERVICE_NS = "http://tempuri.org/"
NAMESPACES = {"soap": SOAP_ENV_NS, "m": SERVICE_NS}


class CalculatorError(Exception):
    pass


def build_envelope(operation, params):
    inner = "".join(
        f"<m:{key}>{escape(str(value))}</m:{key}>"
        for key, value in params.items()
    )
    body = f"<m:{operation}>{inner}</m:{operation}>"

    return (
        '<?xml version="1.0" encoding="utf-8"?>'
        f'<soap:Envelope xmlns:soap="{SOAP_ENV_NS}" xmlns:m="{SERVICE_NS}">'
        f"<soap:Body>{body}</soap:Body>"
        "</soap:Envelope>"
    )


def call_soap(operation, int_a, int_b):
    payload = build_envelope(operation, {"intA": int_a, "intB": int_b})
    response = requests.post(
        SOAP_ENDPOINT,
        data=payload.encode("utf-8"),
        headers={"Content-Type": "text/xml; charset=utf-8"},
        timeout=15,
    )
    response.raise_for_status()

    try:
        root = ET.fromstring(response.text)
    except ET.ParseError as exc:
        raise CalculatorError("Risposta SOAP non valida.") from exc

    fault = root.find(".//soap:Fault", NAMESPACES)
    if fault is not None:
        message = fault.findtext("faultstring") or "Errore SOAP."
        raise CalculatorError(message)

    result_tag = f"{operation}Result"
    result = root.find(f".//m:{result_tag}", NAMESPACES)
    if result is None or result.text is None:
        raise CalculatorError("Impossibile leggere il risultato.")

    return result.text.strip()


def create_app():
    app = Flask(__name__)

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.post("/api/calc")
    def api_calc():
        data = request.get_json(silent=True) or request.form.to_dict()
        operation = (data.get("operation") or "").strip().capitalize()
        int_a = data.get("intA")
        int_b = data.get("intB")

        if operation not in {"Add", "Subtract", "Multiply", "Divide"}:
            return jsonify({"error": "Operazione non valida."}), 400

        try:
            a = int(int_a)
            b = int(int_b)
        except (TypeError, ValueError):
            return jsonify({"error": "Inserisci due numeri interi validi."}), 400

        try:
            result = call_soap(operation, a, b)
        except requests.RequestException as exc:
            return jsonify({"error": f"Errore di rete: {exc}"}), 502
        except CalculatorError as exc:
            return jsonify({"error": str(exc)}), 502

        return jsonify({"operation": operation, "intA": a, "intB": b, "result": result})

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
