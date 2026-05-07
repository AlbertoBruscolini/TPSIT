import os
import json
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

CARS_FILE = os.path.join(os.path.dirname(__file__), 'cars.json')


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/cerca')
def cerca():
    marca        = request.args.get('marca',        '').strip().lower()
    modello      = request.args.get('modello',      '').strip().lower()
    alimentazione = request.args.get('alimentazione', '').strip().lower()
    colore       = request.args.get('colore',       '').strip().lower()

    with open(CARS_FILE, 'r', encoding='utf-8') as f:
        cars = json.load(f)

    risultati = []
    for car in cars:
        if marca         and car['marca'].lower()         != marca:
            continue
        if modello       and car['modello'].lower()       != modello:
            continue
        if alimentazione and car['alimentazione'].lower() != alimentazione:
            continue
        if colore        and car['colore'].lower()        != colore:
            continue
        risultati.append(car)

    return jsonify(risultati)


if __name__ == '__main__':
    app.run(debug=True)
