from flask import Flask, jsonify, send_file

app = Flask(__name__)

PRODUCTS = [
    {
        "codice": "ESEMPIO123",
        "nome": "Notebook",
        "descrizione": "Portatile 14'' con 8GB di RAM.",
        "prezzo": 799.90
    },
    {
        "codice": "CAVIUSB01",
        "nome": "Cavo USB-C",
        "descrizione": "Cavo di ricarica e trasferimento dati da 1 metro.",
        "prezzo": 9.90
    },
    {
        "codice": "MOUSE2024",
        "nome": "Mouse wireless",
        "descrizione": "Mouse ergonomico con batteria integrata.",
        "prezzo": 24.50
    }
]

@app.route('/')
def home():
    return send_file('index.html')

@app.route('/api/prodotti')
def prodotti():
    return jsonify(PRODUCTS)

if __name__ == '__main__':
    app.run(debug=True)
