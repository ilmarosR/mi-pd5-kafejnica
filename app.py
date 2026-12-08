from pathlib import Path
import sqlite3

from flask import Flask, g, jsonify, request, send_from_directory
from werkzeug.exceptions import HTTPException


MAPE = Path(__file__).resolve().parent
app = Flask(__name__, static_folder=None)
app.config['KAFEJNICA_DB'] = str(MAPE / 'kafejnica.db')


def atvert_datubazi():
    # Ceļu nolasa katram jaunam savienojumam, lai to varētu mainīt arī testi.
    if 'db' not in g:
        cels = Path(app.config['KAFEJNICA_DB'])
        jauna = not cels.exists()
        db = sqlite3.connect(str(cels))
        db.row_factory = sqlite3.Row
        db.execute('PRAGMA foreign_keys = ON')
        try:
            if jauna:
                db.executescript((MAPE / 'shema.sql').read_text(encoding='utf-8'))
                db.executescript((MAPE / 'sakuma_dati.sql').read_text(encoding='utf-8'))
                db.commit()
        except Exception:
            db.close()
            raise
        g.db = db
    return g.db


@app.teardown_appcontext
def aizvert_datubazi(kluda):
    db = g.pop('db', None)
    if db is not None:
        db.close()


def kludas_atbilde(teksts, kods=400):
    return jsonify(kluda=teksts), kods


@app.errorhandler(HTTPException)
def http_kluda(kluda):
    return kludas_atbilde('Pieprasījumu neizdevās izpildīt.', kluda.code)


@app.get('/')
def sakumlapa():
    return send_from_directory(MAPE / 'static', 'index.html')


@app.get('/style.css')
def stils():
    return send_from_directory(MAPE / 'static', 'style.css')


@app.get('/app.js')
def skripts():
    return send_from_directory(MAPE / 'static', 'app.js')


@app.get('/api/edieni')
def iegut_edienus():
    rindas = atvert_datubazi().execute(
        'SELECT id, nosaukums, kategorija, cena_centi FROM edieni '
        'WHERE pieejams = ? ORDER BY kategorija, cena_centi', (1,)
    ).fetchall()
    return jsonify([dict(rinda) for rinda in rindas])


def nolasit_pasutijumu(db, id):
    pasutijums = db.execute('SELECT * FROM pasutijumi WHERE id = ?', (id,)).fetchone()
    if pasutijums is None:
        return None
    rindas = db.execute(
        'SELECT e.nosaukums, r.daudzums, r.cena_centi '
        'FROM pasutijuma_rindas AS r JOIN edieni AS e ON e.id = r.ediena_id '
        'WHERE r.pasutijuma_id = ? ORDER BY r.id', (id,)
    ).fetchall()
    dati = dict(pasutijums)
    dati['rindas'] = [dict(rinda) for rinda in rindas]
    dati['kopsumma_centi'] = sum(r['daudzums'] * r['cena_centi'] for r in rindas)
    return dati


@app.get('/api/pasutijumi/<int:id>')
def iegut_pasutijumu(id):
    dati = nolasit_pasutijumu(atvert_datubazi(), id)
    if dati is None:
        return kludas_atbilde('Pasūtījums nav atrasts', 404)
    return jsonify(dati)


@app.post('/api/pasutijumi')
def izveidot_pasutijumu():
    dati = request.get_json(silent=True)
    if not isinstance(dati, dict):
        return kludas_atbilde('Jānosūta JSON objekts.')
    klients = dati.get('klients')
    if not isinstance(klients, str) or not klients.strip() or len(klients) > 40:
        return kludas_atbilde('Klienta vārdam jābūt no 1 līdz 40 rakstzīmēm.')
    rindas = dati.get('rindas')
    if not isinstance(rindas, list) or not rindas:
        return kludas_atbilde('Jāizvēlas vismaz viens ēdiens.')

    # Atkārtotus ēdienus apvieno pirms datu saglabāšanas.
    apvienotas = {}
    for rinda in rindas:
        if not isinstance(rinda, dict):
            return kludas_atbilde('Pasūtījuma rindai jābūt objektam.')
        ediena_id = rinda.get('ediena_id')
        daudzums = rinda.get('daudzums')
        if type(ediena_id) is not int or not 1 <= ediena_id <= 9223372036854775807:
            return kludas_atbilde('Nederīgs ēdiena identifikators.')
        if type(daudzums) is not int or not 1 <= daudzums <= 10:
            return kludas_atbilde('Daudzumam jābūt veselam skaitlim no 1 līdz 10.')
        apvienotas[ediena_id] = apvienotas.get(ediena_id, 0) + daudzums
        if apvienotas[ediena_id] > 10:
            return kludas_atbilde('Apvienotais ēdiena daudzums nedrīkst pārsniegt 10.')

    db = atvert_datubazi()
    # Vienā darījumā pārbauda cenas un saglabā visu pasūtījumu vai neko.
    with db:
        db.execute('BEGIN IMMEDIATE')
        cenas = {}
        for ediena_id in apvienotas:
            ediens = db.execute(
                'SELECT cena_centi FROM edieni WHERE id = ? AND pieejams = ?',
                (ediena_id, 1)
            ).fetchone()
            if ediens is None:
                return kludas_atbilde('Ēdiens neeksistē vai nav pieejams.')
            cenas[ediena_id] = ediens['cena_centi']
        id = db.execute('INSERT INTO pasutijumi (klients) VALUES (?)',
                        (klients.strip(),)).lastrowid
        for ediena_id, daudzums in apvienotas.items():
            db.execute(
                'INSERT INTO pasutijuma_rindas '
                '(pasutijuma_id, ediena_id, daudzums, cena_centi) VALUES (?, ?, ?, ?)',
                (id, ediena_id, daudzums, cenas[ediena_id])
            )
    return jsonify(id=id, klients=klients.strip(), statuss='jauns',
                   kopsumma_centi=sum(apvienotas[e] * cenas[e] for e in apvienotas)), 201


@app.patch('/api/pasutijumi/<int:id>')
def mainit_statusu(id):
    db = atvert_datubazi()
    with db:
        db.execute('BEGIN IMMEDIATE')
        pasutijums = nolasit_pasutijumu(db, id)
        if pasutijums is None:
            return kludas_atbilde('Pasūtījums nav atrasts', 404)
        dati = request.get_json(silent=True)
        if not isinstance(dati, dict):
            return kludas_atbilde('Jānosūta JSON objekts ar statusu.')
        nakamais = {'jauns': 'gatavo', 'gatavo': 'gatavs', 'gatavs': 'izsniegts'}
        statuss = dati.get('statuss')
        if not isinstance(statuss, str) or statuss != nakamais.get(pasutijums['statuss']):
            return kludas_atbilde('Statusu drīkst mainīt tikai vienu soli uz priekšu.')
        db.execute('UPDATE pasutijumi SET statuss = ? WHERE id = ?', (statuss, id))
        pasutijums = nolasit_pasutijumu(db, id)
    return jsonify(pasutijums)


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000)
