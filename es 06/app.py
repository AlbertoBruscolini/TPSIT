from functools import lru_cache
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

import requests
from flask import Flask, jsonify, render_template, request


SOAP_ENDPOINT = "http://webservices.oorsprong.org/websamples.countryinfo/CountryInfoService.wso"
SOAP_ENV_NS = "http://schemas.xmlsoap.org/soap/envelope/"
SERVICE_NS = "http://www.oorsprong.org/websamples.countryinfo"
NAMESPACES = {"soap": SOAP_ENV_NS, "m": SERVICE_NS}


class CountryInfoError(Exception):
    pass


def build_envelope(operation, params=None):
    params = params or {}
    if params:
        inner = "".join(
            f"<web:{key}>{escape(str(value))}</web:{key}>"
            for key, value in params.items()
        )
        body = f"<web:{operation}>{inner}</web:{operation}>"
    else:
        body = f"<web:{operation} />"

    return (
        '<?xml version="1.0" encoding="utf-8"?>'
        '<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/" '
        'xmlns:web="http://www.oorsprong.org/websamples.countryinfo">'
        f"<soap:Body>{body}</soap:Body>"
        "</soap:Envelope>"
    )


def text_of(element, tag):
    child = element.find(f"m:{tag}", NAMESPACES)
    if child is None or child.text is None:
        return ""
    return child.text.strip()


def call_soap(operation, params=None):
    payload = build_envelope(operation, params)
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
        raise CountryInfoError("Risposta SOAP non valida.") from exc

    fault = root.find(".//soap:Fault", NAMESPACES)
    if fault is not None:
        message = fault.findtext("faultstring") or "Errore SOAP."
        raise CountryInfoError(message)

    return root


def parse_countries(root):
    countries = []
    for item in root.findall(".//m:tCountryCodeAndName", NAMESPACES):
        iso_code = text_of(item, "sISOCode")
        name = text_of(item, "sName")
        if iso_code and name:
            countries.append({"iso_code": iso_code, "name": name})
    return countries


def parse_scalar_result(root, result_tag):
    result = root.find(f".//m:{result_tag}", NAMESPACES)
    if result is None or result.text is None:
        return ""
    return result.text.strip()


def parse_full_country_info(root):
    result = root.find(".//m:FullCountryInfoResult", NAMESPACES)
    if result is None:
        return {}

    languages = []
    for language in result.findall(".//m:tLanguage", NAMESPACES):
        code = text_of(language, "sISOCode")
        name = text_of(language, "sName")
        if code or name:
            languages.append({"iso_code": code, "name": name})

    return {
        "iso_code": text_of(result, "sISOCode"),
        "name": text_of(result, "sName"),
        "capital_city": text_of(result, "sCapitalCity"),
        "phone_code": text_of(result, "sPhoneCode"),
        "continent_code": text_of(result, "sContinentCode"),
        "currency_iso_code": text_of(result, "sCurrencyISOCode"),
        "flag_url": text_of(result, "sCountryFlag"),
        "languages": languages,
    }


@lru_cache(maxsize=1)
def get_countries():
    return parse_countries(call_soap("ListOfCountryNamesByCode"))


def create_app():
    app = Flask(__name__)

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/countries")
    def api_countries():
        refresh = request.args.get("refresh") == "1"
        if refresh:
            get_countries.cache_clear()

        try:
            return jsonify(get_countries())
        except (requests.RequestException, CountryInfoError) as exc:
            return jsonify({"error": f"Impossibile caricare i paesi: {exc}"}), 502

    @app.post("/api/query")
    def api_query():
        data = request.get_json(silent=True) or request.form.to_dict()
        iso_code = (data.get("iso_code") or "").strip().upper()
        service = (data.get("service") or "").strip().lower()

        if not iso_code:
            return jsonify({"error": "Seleziona un codice ISO."}), 400

        services = {
            "capital": ("CapitalCity", "CapitalCityResult"),
            "phone": ("CountryIntPhoneCode", "CountryIntPhoneCodeResult"),
            "full": ("FullCountryInfo", "FullCountryInfoResult"),
        }

        if service not in services:
            return jsonify({"error": "Servizio non valido."}), 400

        operation, result_tag = services[service]

        try:
            root = call_soap(operation, {"sCountryISOCode": iso_code})
            if service == "full":
                result = parse_full_country_info(root)
            else:
                result = parse_scalar_result(root, result_tag)

            return jsonify(
                {
                    "iso_code": iso_code,
                    "service": service,
                    "result": result,
                }
            )
        except (requests.RequestException, CountryInfoError) as exc:
            return jsonify({"error": f"Errore durante la richiesta SOAP: {exc}"}), 502

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
