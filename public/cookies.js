/* Aviso de privacidade e cookies. Este site não usa cookies de rastreamento nem de publicidade. */
(function () {
  'use strict';
  var K = 'mmenem-aviso-v1';
  try { if (localStorage.getItem(K)) return; } catch (e) { return; }
  var b = document.createElement('div');
  b.className = 'aviso';
  b.setAttribute('role', 'region');
  b.setAttribute('aria-label', 'Aviso de privacidade');
  b.innerHTML = '<p><strong>Sua privacidade.</strong> Este site não usa cookies de rastreamento nem de publicidade. Guardamos só no seu aparelho o que é necessário para funcionar, como seu progresso no app e suas preferências. <a href="/privacidade/">Saiba mais</a></p><button type="button" class="btn">Entendi</button>';
  b.querySelector('button').addEventListener('click', function () {
    try { localStorage.setItem(K, '1'); } catch (e) {}
    b.classList.add('sai');
    setTimeout(function () { b.remove(); }, 220);
  });
  document.body.appendChild(b);
})();
