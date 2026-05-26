import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch


sys.path.append(str(Path(__file__).resolve().parents[1]))

from app import create_app, get_countries  # noqa: E402


COUNTRIES_XML = """<?xml version="1.0" encoding="utf-8"?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
  <soap:Body>
    <ListOfCountryNamesByCodeResponse xmlns="http://www.oorsprong.org/websamples.countryinfo">
      <ListOfCountryNamesByCodeResult>
        <tCountryCodeAndName>
          <sISOCode>IT</sISOCode>
          <sName>Italy</sName>
        </tCountryCodeAndName>
        <tCountryCodeAndName>
          <sISOCode>US</sISOCode>
          <sName>United States</sName>
        </tCountryCodeAndName>
      </ListOfCountryNamesByCodeResult>
    </ListOfCountryNamesByCodeResponse>
  </soap:Body>
</soap:Envelope>
"""


CAPITAL_XML = """<?xml version="1.0" encoding="utf-8"?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
  <soap:Body>
    <CapitalCityResponse xmlns="http://www.oorsprong.org/websamples.countryinfo">
      <CapitalCityResult>Rome</CapitalCityResult>
    </CapitalCityResponse>
  </soap:Body>
</soap:Envelope>
"""


PHONE_XML = """<?xml version="1.0" encoding="utf-8"?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
  <soap:Body>
    <CountryIntPhoneCodeResponse xmlns="http://www.oorsprong.org/websamples.countryinfo">
      <CountryIntPhoneCodeResult>39</CountryIntPhoneCodeResult>
    </CountryIntPhoneCodeResponse>
  </soap:Body>
</soap:Envelope>
"""


FULL_XML = """<?xml version="1.0" encoding="utf-8"?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
  <soap:Body>
    <FullCountryInfoResponse xmlns="http://www.oorsprong.org/websamples.countryinfo">
      <FullCountryInfoResult>
        <sISOCode>IT</sISOCode>
        <sName>Italy</sName>
        <sCapitalCity>Rome</sCapitalCity>
        <sPhoneCode>39</sPhoneCode>
        <sContinentCode>EU</sContinentCode>
        <sCurrencyISOCode>EUR</sCurrencyISOCode>
        <sCountryFlag>http://example.com/it.png</sCountryFlag>
        <Languages>
          <tLanguage>
            <sISOCode>it</sISOCode>
            <sName>Italian</sName>
          </tLanguage>
        </Languages>
      </FullCountryInfoResult>
    </FullCountryInfoResponse>
  </soap:Body>
</soap:Envelope>
"""


def fake_response(xml_text):
    response = Mock()
    response.text = xml_text
    response.raise_for_status = Mock()
    return response


class CountryInfoAppTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()
        get_countries.cache_clear()

    @patch("app.requests.post")
    def test_countries_endpoint_returns_country_list(self, mock_post):
        mock_post.return_value = fake_response(COUNTRIES_XML)

        response = self.client.get("/api/countries")
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(data[0]["iso_code"], "IT")
        self.assertEqual(data[1]["name"], "United States")

    @patch("app.requests.post")
    def test_capital_query_returns_capital_city(self, mock_post):
        mock_post.return_value = fake_response(CAPITAL_XML)

        response = self.client.post(
            "/api/query",
            json={"iso_code": "IT", "service": "capital"},
        )
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["result"], "Rome")

    @patch("app.requests.post")
    def test_phone_query_returns_phone_code(self, mock_post):
        mock_post.return_value = fake_response(PHONE_XML)

        response = self.client.post(
            "/api/query",
            json={"iso_code": "IT", "service": "phone"},
        )
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["result"], "39")

    @patch("app.requests.post")
    def test_full_query_returns_structured_country_info(self, mock_post):
        mock_post.return_value = fake_response(FULL_XML)

        response = self.client.post(
            "/api/query",
            json={"iso_code": "IT", "service": "full"},
        )
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["result"]["capital_city"], "Rome")
        self.assertEqual(data["result"]["languages"][0]["name"], "Italian")


if __name__ == "__main__":
    unittest.main()
