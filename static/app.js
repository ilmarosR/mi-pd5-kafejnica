const forma = document.querySelector('#pasutijuma-forma');
const edienkarte = document.querySelector('#edienkarte');
const pazinojums = document.querySelector('#pazinojums');
const pasutit = document.querySelector('#pasutit');
const izveles = [];

function nauda(centi) {
  return (centi / 100).toFixed(2).replace('.', ',') + ' €';
}

function raditPazinojumu(vieta, teksts, kluda = false) {
  vieta.textContent = teksts;
  vieta.classList.toggle('kluda', kluda);
}

async function pieprasijums(adrese, iestatijumi) {
  let atbilde;
  try {
    atbilde = await fetch(adrese, iestatijumi);
  } catch {
    throw new Error('Neizdevās sazināties ar serveri. Pārbaudi savienojumu un mēģini vēlreiz.');
  }
  const dati = await atbilde.json();
  if (!atbilde.ok) {
    throw new Error(atbilde.status === 404 ? 'Pasūtījums nav atrasts' : dati.kluda);
  }
  return dati;
}

function atjaunotSummu() {
  const summa = izveles.reduce((kopa, izvele) => {
    const daudzums = Number(izvele.lauks.value);
    return kopa + (izvele.lauks.validity.valid ? daudzums * izvele.ediens.cena_centi : 0);
  }, 0);
  document.querySelector('#kopsumma').textContent = 'Kopā: ' + nauda(summa);
}

async function ieladetEdienkarti() {
  try {
    const edieni = await pieprasijums('/api/edieni');
    edienkarte.replaceChildren();
    const kategorijas = new Map();
    const virsraksti = { 'deserts': 'Deserti', 'dzēriens': 'Dzērieni', 'ēdiens': 'Ēdieni' };
    for (const ediens of edieni) {
      if (!kategorijas.has(ediens.kategorija)) {
        const sadala = document.createElement('section');
        const virsraksts = document.createElement('h3');
        virsraksts.textContent = virsraksti[ediens.kategorija] || ediens.kategorija;
        sadala.append(virsraksts);
        edienkarte.append(sadala);
        kategorijas.set(ediens.kategorija, sadala);
      }
      const rinda = document.createElement('div');
      rinda.className = 'ediens';
      const teksts = document.createElement('div');
      teksts.className = 'ediena-teksts';
      const nosaukums = document.createElement('strong');
      nosaukums.textContent = ediens.nosaukums;
      const cena = document.createElement('span');
      cena.className = 'cena';
      cena.textContent = nauda(ediens.cena_centi);
      teksts.append(nosaukums, cena);
      const etikete = document.createElement('label');
      etikete.className = 'daudzums';
      etikete.textContent = 'Daudzums';
      const lauks = document.createElement('input');
      lauks.type = 'number';
      lauks.min = '0';
      lauks.max = '10';
      lauks.step = '1';
      lauks.value = '0';
      lauks.defaultValue = '0';
      lauks.required = true;
      lauks.setAttribute('aria-label', ediens.nosaukums + ': daudzums');
      lauks.addEventListener('input', atjaunotSummu);
      etikete.append(lauks);
      rinda.append(teksts, etikete);
      kategorijas.get(ediens.kategorija).append(rinda);
      izveles.push({ ediens, lauks });
    }
    if (!edieni.length) edienkarte.textContent = 'Pašlaik nav pieejamu ēdienu.';
    pasutit.disabled = !edieni.length;
  } catch (kluda) {
    raditPazinojumu(edienkarte, kluda.message, true);
  }
}

forma.addEventListener('submit', async (notikums) => {
  notikums.preventDefault();
  pasutit.disabled = true;
  raditPazinojumu(pazinojums, 'Nosūta pasūtījumu…');
  const rindas = izveles.filter(i => Number(i.lauks.value) > 0)
    .map(i => ({ ediena_id: i.ediens.id, daudzums: Number(i.lauks.value) }));
  try {
    const dati = await pieprasijums('/api/pasutijumi', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ klients: document.querySelector('#klients').value, rindas })
    });
    raditPazinojumu(pazinojums, `Pasūtījums Nr. ${dati.id} pieņemts. Kopā ${nauda(dati.kopsumma_centi)}.`);
    forma.reset();
    atjaunotSummu();
    document.querySelector('#pasutijuma-numurs').value = dati.id;
  } catch (kluda) {
    raditPazinojumu(pazinojums, kluda.message, true);
  } finally {
    pasutit.disabled = false;
  }
});

document.querySelector('#statusa-forma').addEventListener('submit', async (notikums) => {
  notikums.preventDefault();
  const vieta = document.querySelector('#statusa-atbilde');
  const poga = notikums.currentTarget.querySelector('button');
  poga.disabled = true;
  raditPazinojumu(vieta, 'Pārbauda pasūtījumu…');
  try {
    const numurs = document.querySelector('#pasutijuma-numurs').value;
    const dati = await pieprasijums('/api/pasutijumi/' + encodeURIComponent(numurs));
    const statusi = { jauns: 'Jauns', gatavo: 'Gatavo', gatavs: 'Gatavs', izsniegts: 'Izsniegts' };
    raditPazinojumu(vieta, `Pasūtījums Nr. ${dati.id}. Statuss: ${statusi[dati.statuss] || dati.statuss}.`);
    const saraksts = document.createElement('ul');
    for (const rinda of dati.rindas) {
      const punkts = document.createElement('li');
      punkts.textContent = `${rinda.nosaukums}: ${rinda.daudzums} × ${nauda(rinda.cena_centi)}`;
      saraksts.append(punkts);
    }
    const summa = document.createElement('p');
    summa.textContent = 'Kopā: ' + nauda(dati.kopsumma_centi);
    vieta.append(saraksts, summa);
  } catch (kluda) {
    raditPazinojumu(vieta, kluda.message, true);
  } finally {
    poga.disabled = false;
  }
});

ieladetEdienkarti();
