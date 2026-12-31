/* Revisão ENEM — flashcards com revisão espaçada. Tudo roda no aparelho (localStorage); funciona offline. */
(function () {
  'use strict';
  var CFG = window.APP_CONFIG || {}, FREE = CFG.FREE_PER_AREA || 12;
  var AREAS = [
    { id: 'matematica', n: 'Matemática', c: '#2e8fea' }, { id: 'linguagens', n: 'Linguagens', c: '#ff7096' },
    { id: 'natureza', n: 'Ciências da Natureza', c: '#6dd285' }, { id: 'humanas', n: 'Ciências Humanas', c: '#ffd934' },
    { id: 'redacao', n: 'Redação', c: '#cfc4ff' }, { id: 'estrategia', n: 'Estratégia e Planejamento', c: '#ff9f43' }
  ];
  var KEY = 'mmenem-revisao-v1', root = document.getElementById('app');
  var cards = [], byId = {}, S, sess = null, deferredInstall = null;

  /* ---------- util ---------- */
  function $(s, r) { return (r || document).querySelector(s); }
  function esc(t) { return String(t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function hoje() { var d = new Date(); return Math.floor((d.getTime() - d.getTimezoneOffset() * 60000) / 864e5); }
  function area(id) { return AREAS.filter(function (a) { return a.id === id; })[0]; }
  function load() {
    try { S = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { S = {}; }
    S.cards = S.cards || {}; S.cfg = S.cfg || { novos: 15 }; S.dias = S.dias || {}; S.unlocked = !!S.unlocked;
  }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} }
  function dia(d) { return S.dias[d] || (S.dias[d] = { rev: 0, novos: 0 }); }
  function streak() {
    var d = hoje(), n = 0;
    if (!(S.dias[d] && S.dias[d].rev)) d--;
    while (S.dias[d] && S.dias[d].rev) { n++; d--; }
    return n;
  }
  function fmt(d) {
    if (d <= 0) return 'agora';
    if (d === 1) return '1 dia';
    if (d < 14) return d + ' dias';
    if (d < 60) return Math.round(d / 7) + ' sem';
    return Math.round(d / 30) + ' meses';
  }
  function sha(t) {
    var b = new TextEncoder().encode(t);
    return crypto.subtle.digest('SHA-256', b).then(function (h) {
      return Array.prototype.map.call(new Uint8Array(h), function (x) { return ('0' + x.toString(16)).slice(-2); }).join('');
    });
  }

  function b64(t) { var b = atob(t), u = new Uint8Array(b.length); for (var i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; }
  // Baixa o pacote exclusivo (criptografado) e abre com o código. Guarda o resultado no aparelho.
  function abrirExtra(code) {
    return fetch('/app/extra.enc').then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (p) {
      return crypto.subtle.importKey('raw', new TextEncoder().encode(code), 'PBKDF2', false, ['deriveKey']).then(function (k) {
        return crypto.subtle.deriveKey({ name: 'PBKDF2', salt: b64(p.s), iterations: 600000, hash: 'SHA-256' }, k, { name: 'AES-GCM', length: 256 }, false, ['decrypt']);
      }).then(function (key) { return crypto.subtle.decrypt({ name: 'AES-GCM', iv: b64(p.i) }, key, b64(p.d)); });
    }).then(function (buf) { return JSON.parse(new TextDecoder().decode(buf)); });
  }
  function juntarExtra() {
    if (!S.unlocked || !S.extra) return;
    var tem = {}; cards.forEach(function (c) { tem[c.id] = 1; });
    var cont = {}; cards.forEach(function (c) { cont[c.a] = (cont[c.a] || 0) + 1; });
    S.extra.forEach(function (c) { if (!tem[c.id]) { cards.push(c); byId[c.id] = c; ordemArea[c.id] = cont[c.a] = (cont[c.a] || 0) + 1; } });
  }
  // Libera com um código válido: guarda o código, abre o pacote exclusivo e recarrega a lista.
  function liberar(code) {
    S.unlocked = true; S.code = code; save();
    return abrirExtra(code).then(function (x) { S.extra = x; save(); juntarExtra(); return true; }).catch(function () { return false; });
  }

  /* ---------- liberação (grátis x completo) ---------- */
  var ordemArea = {};
  function liberado(c) { return S.unlocked || ordemArea[c.id] < FREE; }
  function disponiveis(areaId) {
    return cards.filter(function (c) { return liberado(c) && (!areaId || c.a === areaId); });
  }

  /* ---------- agendamento (SM-2 simplificado) ---------- */
  function proximo(st, nota) { // nota: 0 errei, 1 difícil, 2 bom, 3 fácil
    var r = st ? st.r : 0, i = st ? st.i : 0, e = st ? st.e : 2.5, l = st ? st.l : 0;
    if (nota === 0) return { r: 0, i: 0, e: Math.max(1.3, e - 0.2), l: l + 1 };
    if (nota === 1) return { r: r + 1, i: Math.max(1, Math.round(i * 1.2) || 1), e: Math.max(1.3, e - 0.15), l: l };
    if (nota === 2) return { r: r + 1, i: r === 0 ? 1 : r === 1 ? 3 : Math.round(i * e), e: e, l: l };
    return { r: r + 1, i: r === 0 ? 3 : Math.round(i * e * 1.3), e: e + 0.1, l: l };
  }
  function dias(st, nota) { return proximo(st, nota).i; }

  /* ---------- fila ---------- */
  function embaralhar(a) { for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function fila(areaId) {
    var h = hoje(), disp = disponiveis(areaId);
    var vencidos = embaralhar(disp.filter(function (c) { var s = S.cards[c.id]; return s && s.d <= h; }));
    var restante = Math.max(0, (S.cfg.novos || 15) - dia(h).novos);
    var porArea = {};
    disp.forEach(function (c) { if (!S.cards[c.id]) (porArea[c.a] = porArea[c.a] || []).push(c); });
    var novos = [], k = Object.keys(porArea);
    while (novos.length < restante && k.length) {
      k = k.filter(function (a) { return porArea[a].length; });
      for (var x = 0; x < k.length && novos.length < restante; x++) novos.push(porArea[k[x]].shift());
    }
    return { vencidos: vencidos, novos: novos, todos: vencidos.concat(novos) };
  }

  /* ---------- telas ---------- */
  function home() {
    sess = null;
    var h = hoje(), f = fila(), vistos = Object.keys(S.cards).length, dom = Object.keys(S.cards).filter(function (id) { return S.cards[id].i >= 21; }).length;
    var total = cards.length + (S.unlocked ? 0 : (CFG.PREMIUM_COUNT || 0)), livres = disponiveis().length, st = streak();
    var html = '<section class="ap-hero"><div><p class="eyebrow">REVISÃO ESPAÇADA</p><h1>Revise o ENEM em <span class="underline">10 minutos</span> por dia.</h1>' +
      '<p class="lead">Responda de cabeça, vire o cartão e diga se acertou. O app mostra de novo na hora certa o que você errou.</p></div>' +
      '<div class="ap-tiles"><div class="tile"><b>' + f.todos.length + '</b><span>para hoje</span></div><div class="tile"><b>' + st + '</b><span>' + (st === 1 ? 'dia seguido' : 'dias seguidos') + '</span></div><div class="tile"><b>' + dom + '</b><span>dominados</span></div></div></section>';
    html += f.todos.length
      ? '<div class="ap-go"><button class="btn big" data-act="start">Começar revisão <i>' + f.todos.length + '</i></button><p class="mini">' + f.vencidos.length + ' para revisar • ' + f.novos.length + ' novos</p></div>'
      : '<div class="ap-go"><p class="ap-ok">&#127881; Tudo em dia por hoje!</p><p class="mini">Volte amanhã ou escolha uma área abaixo e aumente o limite de novos em Ajustes.</p></div>';
    html += '<h2 class="ap-h2">Estudar por área</h2><div class="ap-areas">';
    AREAS.forEach(function (a) {
      var tot = cards.filter(function (c) { return c.a === a.id; }), lib = disponiveis(a.id), vis = lib.filter(function (c) { return S.cards[c.id]; }).length, venc = lib.filter(function (c) { var s = S.cards[c.id]; return s && s.d <= h; }).length;
      html += '<button class="ap-area" data-act="area" data-a="' + a.id + '" style="--c:' + a.c + '"><img src="/assets/capas/' + a.id + '.svg" alt="" width="1200" height="630" loading="lazy"><span class="nm">' + esc(a.n) + '</span><span class="pg"><i style="width:' + (lib.length ? Math.round(vis / lib.length * 100) : 0) + '%"></i></span><span class="mt">' + vis + '/' + lib.length + ' vistos' + (venc ? ' • <b>' + venc + ' para revisar</b>' : '') + (lib.length < tot.length ? ' &#128274;' : '') + '</span></button>';
    });
    html += '</div>';
    if (!S.unlocked) {
      html += '<div class="ap-lock"><h2>Versão gratuita: ' + livres + ' de ' + total + ' cartões</h2><p>Desbloqueie todos os cartões do app e mais ' + (CFG.PREMIUM_COUNT || 0) + ' cartões <b>exclusivos</b> (fórmulas, repertório de redação e estratégias de prova) que não estão em nenhum guia do site.</p><div class="ap-lock-btns">' +
        (CFG.CHECKOUT_URL ? '<a class="btn" href="' + esc(CFG.CHECKOUT_URL) + '" target="_blank" rel="noopener">Desbloquear tudo</a>' : '') + '<button class="btn alt" data-act="codigo">Tenho um código</button></div></div>';
    }
    html += '<p class="ap-foot">Seu progresso fica salvo neste aparelho. Use <b>Ajustes</b> para fazer backup.</p>';
    root.innerHTML = html;
  }

  function comecar(areaId) {
    var f = fila(areaId);
    if (!f.todos.length) { aviso('Nada para revisar nesta área agora. Aumente os cartões novos por dia em Ajustes ou volte amanhã.'); return; }
    sess = { q: f.todos.slice(), total: f.todos.length, feitos: 0, n: [0, 0, 0, 0], virado: false, ini: Date.now(), area: areaId || null };
    estudo();
  }

  function estudo() {
    if (!sess.q.length) return fim();
    var c = sess.q[0], a = area(c.a), st = S.cards[c.id], pct = Math.round(sess.feitos / sess.total * 100);
    var front = !sess.virado;
    var html = '<div class="ap-bar"><button class="back" data-act="sair" aria-label="Sair da revisão">&larr; Sair</button><div class="prog" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="' + pct + '"><i style="width:' + pct + '%"></i></div><span class="cnt">' + sess.feitos + '/' + sess.total + '</span></div>';
    html += '<div class="fc' + (front ? '' : ' virado') + '" style="--c:' + a.c + '"><div class="fc-top"><span class="tag">' + esc(a.n) + ' • ' + esc(c.s) + '</span>' + (st ? '' : '<span class="novo">NOVO</span>') + '</div>' +
      '<p class="fc-l">' + (front ? 'Pergunta' : 'Resposta') + '</p><h2 class="fc-t">' + esc(c.q) + '</h2>' +
      (front ? '<button class="btn big virar" data-act="virar">Mostrar resposta</button><p class="mini hint">Pense na resposta antes de virar &bull; <kbd>Espaço</kbd></p>' :
        '<div class="fc-r">' + esc(c.r) + '</div><a class="fc-g" href="' + esc(c.h) + '" target="_blank" rel="noopener">Ver no guia: ' + esc(c.g) + ' &rarr;</a>') + '</div>';
    if (!front) {
      var rot = [['Errei', 'agora'], ['Difícil', fmt(dias(st, 1))], ['Bom', fmt(dias(st, 2))], ['Fácil', fmt(dias(st, 3))]];
      html += '<div class="ap-rate">' + rot.map(function (r, i) { return '<button class="r r' + i + '" data-act="nota" data-n="' + i + '"><b>' + r[0] + '</b><span>' + r[1] + '</span><kbd>' + (i + 1) + '</kbd></button>'; }).join('') + '</div>';
    }
    root.innerHTML = html;
    window.scrollTo(0, 0);
    var b = $('.virar') || $('.r2'); if (b) b.focus({ preventScroll: true });
  }

  function nota(n) {
    if (!sess || !sess.virado) return;
    var c = sess.q.shift(), h = hoje(), st = S.cards[c.id], novo = !st, p = proximo(st, n);
    p.d = h + (n === 0 ? 0 : p.i);
    S.cards[c.id] = p;
    var d = dia(h);
    if (novo && !c._contado) { d.novos++; c._contado = true; }
    d.rev++;
    sess.n[n]++;
    if (n === 0) { sess.q.splice(Math.min(3, sess.q.length), 0, c); } else { sess.feitos++; }
    sess.virado = false; save(); estudo();
  }

  function fim() {
    var s = sess, min = Math.max(1, Math.round((Date.now() - s.ini) / 60000));
    var acertos = s.n[2] + s.n[3], tot = s.n[0] + s.n[1] + s.n[2] + s.n[3];
    root.innerHTML = '<div class="ap-fim"><div class="trofeu">&#127942;</div><h1>Revisão concluída!</h1><p class="lead">' + s.total + ' cartões em ' + min + ' min. Sequência: <b>' + streak() + ' ' + (streak() === 1 ? 'dia' : 'dias') + '</b>.</p>' +
      '<div class="ap-tiles"><div class="tile"><b>' + s.n[0] + '</b><span>errei</span></div><div class="tile"><b>' + s.n[1] + '</b><span>difícil</span></div><div class="tile"><b>' + s.n[2] + '</b><span>bom</span></div><div class="tile"><b>' + s.n[3] + '</b><span>fácil</span></div></div>' +
      '<p class="mini">' + (tot ? Math.round(acertos / tot * 100) : 0) + '% de acertos nesta sessão. O que você errou volta em breve.</p><div class="ap-go"><button class="btn big" data-act="home">Voltar ao início</button></div></div>';
    sess = null;
  }

  /* ---------- modal ---------- */
  var modal = $('#modal'), mc = $('#m-c');
  function abrir(html) { mc.innerHTML = html; modal.hidden = false; var f = $('input,select,button', mc); if (f) f.focus(); }
  function fechar() { modal.hidden = true; mc.innerHTML = ''; }
  function aviso(t) { abrir('<h2 id="m-t">Aviso</h2><p>' + esc(t) + '</p><button class="btn" data-act="fechar">Ok</button>'); }

  function ajustes() {
    abrir('<h2 id="m-t">Ajustes</h2><label class="fld">Cartões novos por dia<select id="cfg-n">' + [5, 10, 15, 20, 30, 50].map(function (n) { return '<option' + (n === (S.cfg.novos || 15) ? ' selected' : '') + '>' + n + '</option>'; }).join('') + '</select></label>' +
      (deferredInstall ? '<button class="btn alt full" data-act="instalar">Instalar o app no celular</button>' : '<p class="mini">Para instalar: no Chrome, menu &rarr; <b>Adicionar à tela inicial</b>. No iPhone (Safari): Compartilhar &rarr; <b>Adicionar à Tela de Início</b>.</p>') +
      '<h3>Backup</h3><p class="mini">Seu progresso fica só neste aparelho. Copie o texto abaixo para guardar ou cole um backup para restaurar.</p><textarea id="bk" rows="3" spellcheck="false"></textarea><div class="row"><button class="btn alt" data-act="copiar">Copiar backup</button><button class="btn alt" data-act="restaurar">Restaurar</button></div>' +
      (S.unlocked ? '<p class="mini">&#9989; Versão completa ativa.</p>' : '<button class="btn alt full" data-act="codigo">Inserir código de acesso</button>') +
      '<button class="danger" data-act="zerar">Apagar meu progresso</button><div class="row"><button class="btn" data-act="salvar-cfg">Salvar</button></div>');
    $('#bk').value = JSON.stringify(S);
  }
  function codigo() {
    abrir('<h2 id="m-t">Código de acesso</h2><p>Digite o código que você recebeu na compra.</p><label class="fld"><input id="cod" type="text" autocomplete="off" autocapitalize="characters" placeholder="SEU-CODIGO"></label><p class="mini" id="cod-m"></p><div class="row"><button class="btn" data-act="validar">Liberar</button></div>');
  }

  /* ---------- eventos ---------- */
  document.addEventListener('click', function (ev) {
    var b = ev.target.closest('[data-act]'); if (!b) return;
    var a = b.getAttribute('data-act');
    if (a === 'start') comecar();
    else if (a === 'area') comecar(b.getAttribute('data-a'));
    else if (a === 'virar') { sess.virado = true; estudo(); }
    else if (a === 'nota') nota(parseInt(b.getAttribute('data-n'), 10));
    else if (a === 'sair') { if (confirm('Sair da revisão? O que você já respondeu fica salvo.')) home(); }
    else if (a === 'home') home();
    else if (a === 'fechar') fechar();
    else if (a === 'codigo') codigo();
    else if (a === 'validar') {
      var v = ($('#cod').value || '').trim().toUpperCase();
      sha(v).then(function (h) {
        if (v && (CFG.CODE_HASHES || []).indexOf(h) >= 0) { $('#cod-m').textContent = 'Liberando…'; liberar(v).then(function (ok) { fechar(); home(); aviso(ok ? 'Pronto! Todos os cartões foram liberados, inclusive os exclusivos.' : 'Código aceito, mas não deu para baixar os cartões exclusivos agora. Conecte-se à internet e tente de novo.'); }); }
        else $('#cod-m').textContent = 'Código não reconhecido. Confira e tente de novo.';
      });
    }
    else if (a === 'salvar-cfg') { S.cfg.novos = parseInt($('#cfg-n').value, 10) || 15; save(); fechar(); if (!sess) home(); }
    else if (a === 'copiar') { var t = $('#bk'); t.select(); try { navigator.clipboard.writeText(t.value); } catch (e) { document.execCommand('copy'); } b.textContent = 'Copiado!'; }
    else if (a === 'restaurar') {
      try { var o = JSON.parse($('#bk').value); if (!o || typeof o.cards !== 'object') throw 0; o.unlocked = S.unlocked; o.extra = S.extra; o.code = S.code; S = o; save(); load(); fechar(); home(); aviso('Backup restaurado.'); }
      catch (e) { aviso('Esse texto não parece um backup válido.'); }
    }
    else if (a === 'zerar') { if (confirm('Apagar todo o progresso deste aparelho? Isso não pode ser desfeito.')) { var u = S.unlocked, e = S.extra, k = S.code; S = { unlocked: u, extra: e, code: k }; save(); load(); fechar(); home(); } }
    else if (a === 'instalar' && deferredInstall) { deferredInstall.prompt(); deferredInstall = null; fechar(); }
  });
  $('#btn-cfg').addEventListener('click', ajustes);
  $('#m-x').addEventListener('click', fechar);
  modal.addEventListener('click', function (e) { if (e.target === modal) fechar(); });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && !modal.hidden) { fechar(); return; }
    if (!sess || !modal.hidden || /INPUT|TEXTAREA|SELECT/.test(e.target.tagName)) return;
    if (!sess.virado && (e.key === ' ' || e.key === 'Enter')) { e.preventDefault(); sess.virado = true; estudo(); }
    else if (sess.virado && /^[1-4]$/.test(e.key)) nota(parseInt(e.key, 10) - 1);
  });
  window.addEventListener('beforeinstallprompt', function (e) { e.preventDefault(); deferredInstall = e; });

  /* ---------- início ---------- */
  load();
  fetch('/app/cartoes.json').then(function (r) { return r.json(); }).then(function (d) {
    cards = d; var cont = {};
    cards.forEach(function (c) { byId[c.id] = c; cont[c.a] = (cont[c.a] || 0); ordemArea[c.id] = cont[c.a]++; });
    juntarExtra();
    home();
    if (S.unlocked && !S.extra && S.code) liberar(S.code).then(function (ok) { if (ok && !sess) home(); });
    var q = new URLSearchParams(location.search).get('codigo');
    if (q && !S.unlocked) {
      var v = q.trim().toUpperCase();
      sha(v).then(function (h) {
        if ((CFG.CODE_HASHES || []).indexOf(h) >= 0) { history.replaceState(null, '', '/app/'); liberar(v).then(function (ok) { home(); aviso(ok ? 'Pronto! Todos os cartões foram liberados, inclusive os exclusivos.' : 'Link aceito, mas não deu para baixar os cartões exclusivos agora. Conecte-se à internet e abra o link de novo.'); }); }
        else { history.replaceState(null, '', '/app/'); aviso('Esse link de acesso não é válido. Use o código recebido na compra em Ajustes.'); }
      });
    }
  }).catch(function () { root.innerHTML = '<p class="nada">Não foi possível carregar os cartões. Conecte-se à internet uma vez para baixar.</p>'; });
  if ('serviceWorker' in navigator) navigator.serviceWorker.register('/app/sw.js', { scope: '/app/' }).catch(function () {});
})();
