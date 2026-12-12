// pagekit.js: copy buttons, ticks, paused players and decisions for every pagekit page. Sends nothing anywhere.
(function () {
  const STORE = document.body.dataset.store || location.pathname;

  // ---- copy: a button copies data-text, or the textContent (never innerText) of the element named by data-target
  function fallbackCopy(t) {
    const ta = document.createElement('textarea');
    ta.value = t; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0';
    document.body.appendChild(ta); ta.select();
    let ok = false; try { ok = document.execCommand('copy'); } catch (e) {}
    ta.remove(); return ok;
  }
  function copy(t, done, fail) {
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(t).then(done, () => (fallbackCopy(t) ? done() : fail()));
    else (fallbackCopy(t) ? done() : fail());
  }
  document.querySelectorAll('button.cp').forEach(b => b.addEventListener('click', () => {
    const el = b.dataset.target && document.getElementById(b.dataset.target);
    const t = b.dataset.text != null ? b.dataset.text : (el ? el.textContent : '');
    const lab = b.textContent;
    copy(t, () => { b.textContent = 'Copied'; b.classList.add('copied'); },
         () => { b.textContent = 'Press Ctrl+C'; if (el) { const r = document.createRange(); r.selectNodeContents(el); const s = getSelection(); s.removeAllRanges(); s.addRange(r); } });
    setTimeout(() => { b.textContent = lab; b.classList.remove('copied'); }, 1600);
  }));

  // ---- ticks: "made" marks per card, kept in localStorage
  const TK = 'pagekit-ticks:' + STORE;
  let ticks = {}; try { ticks = JSON.parse(localStorage.getItem(TK) || '{}'); } catch (e) {}
  const boxes = [...document.querySelectorAll('input.done')];
  function countTicks() {
    const e = document.getElementById('tickcount'); if (!e) return;
    e.textContent = boxes.filter(i => i.checked).length + ' of ' + boxes.length + ' ' + (e.dataset.word || 'done');
  }
  boxes.forEach(i => {
    i.checked = !!ticks[i.dataset.id]; i.closest('.card').classList.toggle('done', i.checked);
    i.addEventListener('change', () => {
      ticks[i.dataset.id] = i.checked; try { localStorage.setItem(TK, JSON.stringify(ticks)); } catch (e) {}
      i.closest('.card').classList.toggle('done', i.checked); countTicks();
    });
  });
  const clear = document.getElementById('clearticks');
  if (clear) clear.addEventListener('click', () => {
    ticks = {}; try { localStorage.removeItem(TK); } catch (e) {}
    boxes.forEach(i => { i.checked = false; i.closest('.card').classList.remove('done'); }); countTicks();
  });
  countTicks();

  // ---- paused players: nothing starts by itself, and only one plays at a time
  const vids = [...document.querySelectorAll('video')];
  vids.forEach(v => { v.autoplay = false; v.removeAttribute('autoplay'); v.pause();
    v.addEventListener('play', () => vids.forEach(o => { if (o !== v) o.pause(); })); });

  // ---- decisions: each sits next to its picture (choice, pick) or, with no picture, in Decide; all are collected
  //      here: pre-ticked defaults (data-default), localStorage, Copy JSON, Save .json, Reset to defaults
  const metaEl = document.getElementById('pk-meta');
  if (!metaEl) return;
  const META = JSON.parse(metaEl.textContent);
  const KEY = 'pagekit-decisions:' + META.project + ':' + META.page;
  const decs = [...document.querySelectorAll('.dec')];
  const def = d => d.dataset.default != null ? d.dataset.default : (META.defaults || {})[d.dataset.id];
  const load = () => { try { return JSON.parse(localStorage.getItem(KEY) || '{}'); } catch (e) { return {}; } };
  const save = s => { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) {} };
  function state() {
    const s = {};
    decs.forEach(d => { const r = d.querySelector('input[type=radio]:checked');
      s[d.dataset.id] = { answer: r ? r.value : null, note: d.querySelector('textarea').value.trim() }; });
    return s;
  }
  function paint() {
    const s = state(); let n = 0, changed = 0;
    decs.forEach(d => { const a = s[d.dataset.id].answer; d.classList.toggle('done', !!a); if (a) n++;
      const ch = a !== def(d); d.classList.toggle('changed', ch); if (ch) changed++;
      d.querySelectorAll('.pk-item').forEach(c => { const r = c.querySelector('input[type=radio]'); c.classList.toggle('chosen', !!(r && r.checked)); }); });
    document.getElementById('decstatus').textContent = n + ' of ' + decs.length + ' answered · ' + changed + ' changed from my call';
    save(s);
  }
  function restore() {
    const s = load();
    decs.forEach(d => { const v = s[d.dataset.id]; if (!v) return;
      if (v.answer) { const r = [...d.querySelectorAll('input[type=radio]')].find(x => x.value === v.answer); if (r) r.checked = true; }
      if (v.note) d.querySelector('textarea').value = v.note; });
    paint();
  }
  function payload() {
    const s = state();
    return JSON.stringify({ project: META.project, page: META.page, checkpoint: META.checkpoint, pageBuilt: META.built,
      savedAt: new Date().toISOString(),
      decisions: decs.map(d => { const v = s[d.dataset.id];
        return { id: d.dataset.id, question: d.dataset.question, answer: v.answer, note: v.note,
                 isDefault: v.answer !== null && v.answer === def(d) }; }) }, null, 2);
  }
  function flash(t) { document.getElementById('decstatus').textContent = t; setTimeout(paint, 2500); }
  function showJson(t, msg) { const ta = document.getElementById('jsonout'); ta.style.display = 'block'; ta.value = t; ta.focus(); ta.select(); flash(msg); }
  document.getElementById('copyjson').addEventListener('click', () => {
    const t = payload();
    copy(t, () => flash('Copied as JSON'), () => showJson(t, 'Select the JSON below and copy it'));
  });
  document.getElementById('savejson').addEventListener('click', () => {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([payload()], { type: 'application/json' }));
    a.download = (META.project + '-' + META.checkpoint + '-decisions.json').replace(/[^\w.-]+/g, '-');
    document.body.appendChild(a); a.click(); a.remove(); flash('Saved .json');
  });
  document.getElementById('usedefaults').addEventListener('click', () => {
    decs.forEach(d => { const r = [...d.querySelectorAll('input[type=radio]')].find(x => x.value === def(d)); if (r) r.checked = true; });
    paint();
  });
  decs.forEach(d => d.addEventListener('input', paint));
  restore();
})();
