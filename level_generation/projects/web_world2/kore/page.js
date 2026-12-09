(function () {
  const $$ = (sel, root) => Array.from((root || document).querySelectorAll(sel));

  function press(group, button) {
    group.forEach(b => { const on = b === button; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); });
  }

  // star chart states
  const chartButtons = $$('[data-chart]');
  chartButtons.forEach(b => b.addEventListener('click', () => {
    press(chartButtons, b);
    const wrap = document.querySelector('.chartwrap');
    wrap.dataset.state = b.dataset.chart;
    $$('[data-chartcard]').forEach(c => c.classList.toggle('is-hidden', c.dataset.chartcard !== b.dataset.chart));
  }));

  // dungeon filter
  const dButtons = $$('[data-dfilter]');
  dButtons.forEach(b => b.addEventListener('click', () => {
    press(dButtons, b);
    const f = b.dataset.dfilter;
    $$('.dng').forEach(d => { d.hidden = !(f === 'all' || d.dataset.map === f || d.dataset.size === f); });
  }));

  // views filter
  const vButtons = $$('[data-vfilter]');
  vButtons.forEach(b => b.addEventListener('click', () => {
    press(vButtons, b);
    const f = b.dataset.vfilter;
    $$('.vmap').forEach(d => { d.hidden = !(f === 'all' || d.dataset.vgroup === f); });
  }));

  // bestiary filter
  const bButtons = $$('[data-bfilter]');
  bButtons.forEach(b => b.addEventListener('click', () => {
    press(bButtons, b);
    const f = b.dataset.bfilter;
    $$('#beasts tbody tr').forEach(r => { r.hidden = !(f === 'all' || r.dataset.side === f || r.dataset.body === f); });
  }));

  // map sketch layers
  $$('[data-layer]').forEach(box => box.addEventListener('change', () => {
    box.closest('.chip').classList.toggle('on', box.checked);
    $$('.mapsvg').forEach(svg => svg.classList.toggle('hide-' + box.dataset.layer, !box.checked));
  }));

  // lightbox
  const dialog = document.getElementById('lightbox');
  const big = document.getElementById('lb-img');
  $$('.zoom').forEach(z => z.addEventListener('click', () => {
    if (!dialog.showModal) { return; }
    big.src = z.dataset.full;
    big.alt = z.querySelector('img').alt;
    dialog.showModal();
  }));
  document.getElementById('lb-close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', e => { if (e.target === dialog) { dialog.close(); } });
})();
