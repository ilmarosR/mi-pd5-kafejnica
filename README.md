# Kafejnīca „Pupiņa”

Mācību tīmekļa lietotne: klients izvēlas ēdienus, nosūta pasūtījumu un pēc tā numura pārbauda statusu. Barista maina statusu ar REST API, bez atsevišķas lapas.

## Uzstādīšana

Nepieciešams Python 3 ar `pip`. Saskarne izmanto HTML, CSS un parastu JavaScript; serveris — Flask; datubāze — Python iebūvēto SQLite. Atsevišķs datubāzes serveris nav jāinstalē.

Atver termināli projekta mapē. Izveido virtuālo vidi (atsevišķu vietu projekta Python atkarībām):

```sh
python3 -m venv .venv
```

Aktivizē vidi macOS vai Linux:

```sh
source .venv/bin/activate
```

Windows PowerShell aktivizēšanas komanda:

```powershell
.venv\Scripts\Activate.ps1
```

Instalē Flask un tā nepieciešamās atkarības no [requirements.txt](requirements.txt):

```sh
python -m pip install -r requirements.txt
```

Turpmākās komandas izpildi projekta mapē ar aktivizētu virtuālo vidi. Windows vidē, ja `python3` nav pieejams, virtuālās vides izveidei izmanto `py -m venv .venv`.

## Lietotnes palaišana

Palaid serveri:

```sh
python app.py
```

Pārlūkā atver [http://127.0.0.1:5000/](http://127.0.0.1:5000/). Izvēlies daudzumus, ievadi vārdu un nospied „Pasūtīt”. Saņemto pasūtījuma numuru izmanto sadaļā „Vai pasūtījums jau gatavs?”.

Serveri aptur ar `Ctrl+C`.

Pirmajā pieprasījumā, kuram vajadzīga datubāze, lietotne automātiski izveido `kafejnica.db`, ja faila vēl nav: vispirms izpilda [shema.sql](shema.sql), tad [sakuma_dati.sql](sakuma_dati.sql). Esošā datubāzē sākuma datus atkārtoti neielādē. Noklusējuma datubāze atrodas blakus [app.py](app.py); tās ceļu nosaka `app.config["KAFEJNICA_DB"]`.

## Testu palaišana

Visi 26 testi (serveris nav jāpalaiž atsevišķi):

```sh
python testi.py
```

Atsevišķas testu grupas:

```sh
python testi.py db
python testi.py sql
python testi.py api
python testi.py ui
```

Grupas pārbauda attiecīgi datubāzes shēmu (7 testi), SQL vaicājumus (3), REST API (13) un saskarnes failu pieejamību un piesaisti (3). API testi izmanto atsevišķu pagaidu datubāzi, nevis lietotnes pasūtījumus. Saskarnes testi neaizstāj manuālu pārbaudi pārlūkā: pārbaudi arī pasūtīšanu, statusa meklēšanu un šauru ekrānu.

Lai atsevišķi izmēģinātu SQL vaicājumu ar sākuma datiem:

```sh
python palaist_sql.py vaicajumi/v1.sql
```

## Failu struktūra

| Fails vai mape | Nozīme |
|---|---|
| [app.py](app.py) | Flask serveris, REST API un savienojums ar datubāzi. |
| [static/index.html](static/index.html) | Lapas saturs un formas. |
| [static/style.css](static/style.css) | Krāsas, noformējums un pielāgošanās ekrāna platumam. |
| [static/app.js](static/app.js) | Ēdienkartes ielāde, summas aprēķins, pasūtīšana un statusa pārbaude. |
| [shema.sql](shema.sql) | Trīs datubāzes tabulas un to ierobežojumi. |
| [sakuma_dati.sql](sakuma_dati.sql) | Sākuma ēdieni un pasūtījumi; šo failu nemaina. |
| [vaicajumi/v1.sql](vaicajumi/v1.sql) | Pieejamo ēdienu saraksts. |
| [vaicajumi/v2.sql](vaicajumi/v2.sql) | Katra pasūtījuma kopsumma. |
| [vaicajumi/v3.sql](vaicajumi/v3.sql) | Trīs visvairāk pārdotie ēdieni. |
| [palaist_sql.py](palaist_sql.py) | Palīgrīks SQL izmēģināšanai ar sākuma datiem. |
| [testi.py](testi.py) | Automātiskie testi; šo failu nemaina. |
| [requirements.txt](requirements.txt) | Flask atkarības norāde. |
| [prasibas.md](prasibas.md) | Lietotnes prasības un precizējumi. |
| [AGENTS.md](AGENTS.md) | Darba noteikumi MI aģentam. |

`kafejnica.db` ir automātiski ģenerētais SQLite datu fails.

## REST API

Bāzes adrese: `http://127.0.0.1:5000`. API izmanto JSON; POST un PATCH pieprasījumiem jānorāda `Content-Type: application/json`. Visas cenas un summas ir veselos centos.

| Metode | Galapunkts | Darbība un atbilde | Statusa kodi |
|---|---|---|---|
| GET | `/api/edieni` | Pieejamie ēdieni: `id`, `nosaukums`, `kategorija`, `cena_centi`; kārtoti pēc kategorijas un cenas augoši. | `200` |
| POST | `/api/pasutijumi` | Izveido pasūtījumu; atgriež `id`, `klients`, `statuss`, `kopsumma_centi`. | `201` — izveidots; `400` — nederīgi dati. |
| GET | `/api/pasutijumi/<id>` | Atgriež pasūtījuma numuru, klientu, statusu, izveides laiku, rindas un kopsummu. | `200` — atrasts; `404` — nav atrasts. |
| PATCH | `/api/pasutijumi/<id>` | Maina statusu un atgriež atjaunināto pasūtījumu tādā pašā formātā kā GET. | `200` — mainīts; `400` — nederīgi dati vai neatļauta pāreja; `404` — nav atrasts. |

`<id>` vietā liek pasūtījuma numuru, piemēram, `/api/pasutijumi/3`.

### Jauna pasūtījuma dati

```json
{"klients": "Marta", "rindas": [{"ediena_id": 2, "daudzums": 2}, {"ediena_id": 7, "daudzums": 1}]}
```

Klienta vārds nedrīkst būt tukšs vai garāks par 40 rakstzīmēm. Jāizvēlas vismaz viens pieejams ēdiens, daudzumam jābūt veselam skaitlim no 1 līdz 10. Atkārtotus ēdienus apvieno; arī apvienotais daudzums nedrīkst pārsniegt 10. Cenas paņem serveris un saglabā pasūtīšanas brīdī, tādēļ vēlākas ēdienkartes cenu izmaiņas nemaina vecos pasūtījumus. Nederīgs pasūtījums netiek saglabāts.

### Statusa maiņas dati

```json
{"statuss": "gatavo"}
```

Atļauta tikai viena soļa pāreja: `jauns → gatavo → gatavs → izsniegts`. Statusa maiņai šajā mācību versijā nav piekļuves aizsardzības.

Kļūdas atbilde satur paskaidrojumu latviski:

```json
{"kluda": "Pasūtījums nav atrasts"}
```
