// v9-voorbeeldpagina's: aanvulling op v8.js (dat blijft de advertenties, inbox, chat, zoom en lightbox doen).
(() => {
  // Rekenvoorbeeld: budget per dag × 30 × gekozen aanname. Geen belofte; de aanname staat zichtbaar op de pagina.
  const box = document.getElementById('rekenvoorbeeld');
  if (!box) return;
  const eur = new Intl.NumberFormat('nl-NL', { style: 'currency', currency: 'EUR', maximumFractionDigits: 0 });
  const round = v => Math.round(v / 50) * 50;
  const $ = id => document.getElementById(id);
  const fee = +box.dataset.fee || 0;
  const update = () => {
    const b = +$('c9-budget').value, m = b * 30;
    const r = +(box.querySelector('input[name=c9r]:checked') || { value: 2 }).value;
    $('c9-budget-v').textContent = eur.format(b);
    $('c9-budget-m').textContent = eur.format(m);
    $('c9-omzet').textContent = eur.format(round(m * r));
    if (fee && $('c9-fee')) { $('c9-fee').textContent = eur.format(fee); $('c9-tot').textContent = eur.format(m + fee); }
  };
  box.addEventListener('input', update);
  update();
})();

(() => {
  // Tijdlijn met invalshoeken loopt vol zodra hij in beeld is.
  const sec = document.querySelector('.fl-sec');
  if (!sec) return;
  if (!('IntersectionObserver' in window)) return sec.classList.add('in');
  const io = new IntersectionObserver(([en]) => { if (en.isIntersecting) { sec.classList.add('in'); io.disconnect(); } }, { threshold: .25 });
  io.observe(sec);
})();
