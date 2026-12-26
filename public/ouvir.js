/* Leitor de guias: usa a voz do próprio navegador (Web Speech API). */
(function () {
  var box = document.getElementById('ouvir');
  if (!box) return;
  var synth = window.speechSynthesis;
  if (!synth || typeof SpeechSynthesisUtterance === 'undefined') { box.hidden = true; return; }
  var btn = box.querySelector('.ouvir-btn'), sel = box.querySelector('select'), st = box.querySelector('.ouvir-st');
  var chunks = [], idx = 0, playing = false, token = 0, cur = null;

  function build() {
    var art = document.querySelector('main.article'), out = [], stop = false;
    art.querySelectorAll('h1,h2,h3,p,li').forEach(function (el) {
      if (stop || el.closest('.rel,#ouvir,.crumb,.voltar,.eyebrow')) return;
      if (el.tagName === 'H2' && /^fontes/i.test(el.textContent.trim())) { stop = true; return; }
      var t = el.textContent.replace(/\s+/g, ' ').trim();
      if (!t) return;
      var parts = t.split(/(?<=[.!?:;])\s+/), buf = '';
      parts.forEach(function (s) {
        if ((buf + ' ' + s).length > 180 && buf) { out.push({ t: buf, el: el }); buf = s; }
        else buf = buf ? buf + ' ' + s : s;
      });
      if (buf) out.push({ t: buf, el: el });
    });
    return out;
  }
  function voz() {
    var v = synth.getVoices();
    return v.filter(function (x) { return /^pt[-_]BR/i.test(x.lang); })[0] || v.filter(function (x) { return /^pt/i.test(x.lang); })[0] || null;
  }
  function mark(el) {
    if (cur) cur.classList.remove('lendo');
    cur = el; if (el) el.classList.add('lendo');
  }
  function label() {
    btn.textContent = playing ? '\u23F8 Pausar' : (idx > 0 && idx < chunks.length ? '\u25B6 Continuar' : '\u25B6 Ouvir este guia');
    btn.setAttribute('aria-pressed', playing ? 'true' : 'false');
    st.textContent = chunks.length && idx > 0 ? Math.min(100, Math.round(idx / chunks.length * 100)) + '%' : '';
  }
  function speak() {
    if (!playing) return;
    if (idx >= chunks.length) { playing = false; idx = 0; mark(null); label(); st.textContent = 'Fim'; return; }
    var my = ++token, c = chunks[idx], u = new SpeechSynthesisUtterance(c.t);
    u.lang = 'pt-BR'; u.rate = parseFloat(sel.value) || 1;
    var v = voz(); if (v) u.voice = v;
    u.onend = function () { if (my === token && playing) { idx++; label(); speak(); } };
    u.onerror = function (e) { if (my === token && e.error !== 'canceled' && e.error !== 'interrupted') { playing = false; mark(null); label(); st.textContent = 'Não foi possível ler.'; } };
    mark(c.el); label();
    synth.speak(u);
  }
  function parar() { token++; synth.cancel(); }
  btn.addEventListener('click', function () {
    if (playing) { playing = false; parar(); label(); return; }
    if (!chunks.length) chunks = build();
    if (idx >= chunks.length) idx = 0;
    playing = true; synth.cancel(); speak();
  });
  sel.addEventListener('change', function () { if (playing) { parar(); synth.cancel(); speak(); } });
  window.addEventListener('pagehide', function () { playing = false; parar(); });
  if (synth.onvoiceschanged !== undefined) synth.onvoiceschanged = function () {};
})();
