'use strict';

const $ = id => document.getElementById(id);
const panes = [...document.querySelectorAll('.pane')];
const images = panes.map(pane => pane.querySelector('img'));
const zoom = $('zoom');
let record, token, pair, selectedId, expiry, timer;
let dirty = false;
let busy = false;
let available = false;
let aligned = false;
let hasBackup = false;
let conflicted = false;
let adjusting = false;

const selected = () => record?.pins.find(pin => pin.id === selectedId);
const status = message => { $('save-status').textContent = message; };

function controls() {
  $('save').disabled = !dirty || busy || conflicted;
  $('restore').disabled = !available || busy || dirty || conflicted || !hasBackup;
  $('export').disabled = !record;
  $('import-button').disabled = !aligned || busy || conflicted;
  $('add-center').disabled = !aligned || conflicted || record.pins.length >= 500;
  $('extend').disabled = !available;
}

async function request(path, payload) {
  const response = await fetch(path, {
    signal: AbortSignal.timeout(8000),
    ...(payload === undefined ? {} : {
      method:'POST',
      headers:{'Content-Type':'application/json','X-Review-Token':token},
      body:JSON.stringify(payload)
    })
  });
  const data = await response.json();
  if (!response.ok) {
    if (response.status === 409) conflicted = true;
    throw new Error(data.error || 'The local reviewer could not complete the request.');
  }
  return data;
}

function tick() {
  const minutes = Math.max(0, Math.ceil((expiry * 1000 - Date.now()) / 60000));
  $('session').textContent = minutes ? `Session: ${Math.floor(minutes / 60)}h ${minutes % 60}m` : 'Session expired';
}

function renderPins() {
  const pin = selected();
  $('selected').hidden = !pin;
  if (pin) {
    $('selected-title').textContent = `Pin ${pin.id}`;
    $('note').value = pin.note;
    $('x').value = +(pin.x * 100).toFixed(2);
    $('y').value = +(pin.y * 100).toFixed(2);
  }
  const list = $('pins');
  list.replaceChildren();
  for (const pane of panes) pane.querySelector('.markers').replaceChildren();
  for (const item of record.pins) {
    const button = document.createElement('button');
    button.textContent = `#${item.id} · ${item.note.trim().slice(0, 64) || 'Untitled note'}`;
    button.setAttribute('aria-pressed', item.id === selectedId);
    button.addEventListener('click', () => choose(item.id, 'note', true));
    const row = document.createElement('li');
    row.append(button);
    list.append(row);
    for (const pane of panes) {
      const marker = document.createElement('button');
      marker.className = 'marker';
      marker.textContent = item.id;
      marker.style.left = `${item.x * 100}%`;
      marker.style.top = `${item.y * 100}%`;
      marker.setAttribute('aria-label', `Pin ${item.id}`);
      marker.setAttribute('aria-pressed', item.id === selectedId);
      marker.addEventListener('click', () => choose(item.id, 'note'));
      pane.querySelector('.markers').append(marker);
    }
  }
  if (!record.pins.length) {
    const empty = document.createElement('li');
    empty.textContent = 'Click either image to add a pin.';
    list.append(empty);
  }
  controls();
}

function choose(id, focus, center = false) {
  selectedId = id;
  renderPins();
  if (center) {
    const {x,y} = selected();
    for (const pane of panes) {
      const canvas = pane.firstElementChild;
      pane.scrollTo(x * canvas.offsetWidth - pane.clientWidth / 2, y * canvas.offsetHeight - pane.clientHeight / 2);
    }
  }
  if (focus) $(focus).focus({preventScroll:true});
}

function addPin(x, y) {
  if (!aligned || conflicted || record.pins.length >= 500) return;
  const id = record.nextId++;
  record.pins.push({id, x, y, note:''});
  choose(id, 'note');
  changed();
}

function changed() {
  dirty = true;
  controls();
  if (conflicted) return;
  status('Changes pending');
  clearTimeout(timer);
  timer = setTimeout(save, 500);
}

async function save() {
  clearTimeout(timer);
  if (busy || !dirty || conflicted) return;
  busy = true;
  dirty = false;
  controls();
  status('Saving…');
  try {
    const state = await request('/api/save', record);
    record.revision = state.record.revision;
    hasBackup = state.backup;
    status(dirty ? 'Changes pending' : 'Saved to workspace');
  } catch (error) {
    dirty = true;
    status(error.message);
    return;
  } finally {
    busy = false;
    controls();
  }
  if (dirty) save();
}

function applyZoom() {
  if (!aligned) return;
  for (const pane of panes) {
    const canvas = pane.firstElementChild;
    const img = canvas.querySelector('img');
    canvas.style.width = `${zoom.value === 'fit' ? pane.clientWidth : img.naturalWidth * Number(zoom.value)}px`;
  }
  const pin = selected();
  if (pin) choose(pin.id, null, true);
}

function synchronize(from, to) {
  if (adjusting) return;
  adjusting = true;
  const x = (from.scrollLeft + from.clientWidth / 2) / from.firstElementChild.offsetWidth;
  const y = (from.scrollTop + from.clientHeight / 2) / from.firstElementChild.offsetHeight;
  to.scrollTo(x * to.firstElementChild.offsetWidth - to.clientWidth / 2, y * to.firstElementChild.offsetHeight - to.clientHeight / 2);
  requestAnimationFrame(() => { adjusting = false; });
}

for (const [index,pane] of panes.entries()) {
  pane.addEventListener('scroll', () => { if (aligned) synchronize(pane, panes[1 - index]); });
  const image = images[index];
  image.addEventListener('click', event => {
    const rect = image.getBoundingClientRect();
    addPin((event.clientX - rect.left) / rect.width, (event.clientY - rect.top) / rect.height);
  });
}
$('add-center').addEventListener('click', () => addPin(.5, .5));
zoom.addEventListener('change', applyZoom);
window.addEventListener('resize', applyZoom);
$('note').addEventListener('input', () => {
  selected().note = $('note').value;
  const row = record.pins.indexOf(selected());
  $('pins').children[row].firstElementChild.textContent = `#${selectedId} · ${selected().note.trim().slice(0,64) || 'Untitled note'}`;
  changed();
});
for (const axis of ['x','y']) {
  $(axis).addEventListener('change', () => {
    if ($(axis).value.trim() && Number.isFinite($(axis).valueAsNumber)) {
      selected()[axis] = Math.max(0, Math.min(100, $(axis).valueAsNumber)) / 100;
      changed();
    }
    choose(selectedId, axis, true);
  });
}
$('remove').addEventListener('click', () => {
  record.pins = record.pins.filter(pin => pin.id !== selectedId);
  selectedId = undefined;
  renderPins();
  $('add-center').focus();
  changed();
});
$('save').addEventListener('click',save);
document.addEventListener('keydown', event => {
  if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 's') {
    event.preventDefault();
    save();
  }
});
window.addEventListener('beforeunload', event => {
  if (dirty || busy) { event.preventDefault(); event.returnValue = ''; }
});

$('extend').addEventListener('click', async () => {
  try {
    expiry = (await request('/api/extend', {})).expires;
    tick();
    if (dirty) save();
  } catch (error) { status(error.message); }
});
$('restore').addEventListener('click', async () => {
  if (dirty || busy || !confirm('Restore the previous save? Your current saved notes will become the recovery copy.')) return;
  busy = true;
  controls();
  try {
    const result = await request('/api/restore', {revision:record.revision});
    if (!dirty) {
      record = result.record;
      selectedId = undefined;
      status('Previous save restored');
    } else {
      conflicted = true;
      status('Restore completed while you were editing. Download your draft before reloading.');
    }
    hasBackup = result.backup;
    renderPins();
  } catch (error) { status(error.message); }
  finally { busy = false; controls(); }
});
$('export').addEventListener('click', () => {
  const url = URL.createObjectURL(new Blob([JSON.stringify({pair, ...record}, null, 2)], {type:'application/json'}));
  const link = document.createElement('a');
  link.href = url;
  link.download = 'scene-pins.json';
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
$('import-button').addEventListener('click', () => $('import').click());
$('import').addEventListener('change', async event => {
  const file = event.target.files[0];
  if (!file) return;
  try {
    if (file.size > 4 * 1024 * 1024) throw new Error('That note file is too large.');
    const incoming = JSON.parse(await file.text());
    if (incoming.schema !== 1 || !Array.isArray(incoming.pins) ||
        incoming.pins.length + record.pins.length > 500 ||
        incoming.pins.some(pin => !pin ||
          !Number.isSafeInteger(pin.id) || pin.id < 1 || pin.id >= 1e9 ||
          !['x','y'].every(axis => Number.isFinite(pin[axis]) && pin[axis] >= 0 && pin[axis] <= 1) ||
          typeof pin.note !== 'string' || pin.note.length > 1200)) {
      throw new Error('That file is not a compatible pin export.');
    }
    if (!confirm('Carry these pins into the current image pair? Use this only when both revisions line up.')) return;
    const used = new Set(record.pins.map(pin => pin.id));
    for (const pin of incoming.pins) {
      const id = used.has(pin.id) ? record.nextId : pin.id;
      used.add(id);
      record.nextId = Math.max(record.nextId, id + 1);
      record.pins.push({id, x:pin.x, y:pin.y, note:pin.note});
    }
    renderPins();
    changed();
  } catch (error) { status(error.message); }
  finally { event.target.value = ''; }
});

async function init() {
  try {
    const state = await request('/api/review');
    ({record, token, pair, expires:expiry, backup:hasBackup} = state);
    available = true;
    $('reference-name').textContent = state.images[0];
    $('candidate-name').textContent = state.images[1];
    await Promise.all(images.map(image => image.decode()));
    const [a,b] = images.map(image => image.naturalWidth / image.naturalHeight);
    aligned = Math.abs(a / b - 1) < .01;
    if (!aligned) {
      $('alignment').textContent = 'The image proportions differ. Align both images to the same crop before placing or carrying pins.';
      $('alignment').hidden = false;
    }
    applyZoom();
    renderPins();
    status('Workspace ready');
    tick();
    setInterval(tick, 10000);
  } catch (error) {
    status(error.message);
    controls();
  }
}
init();
