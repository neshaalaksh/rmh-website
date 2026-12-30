const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
$$('[data-year]').forEach(x => x.textContent = new Date().getFullYear());

// Phone menu
const menu = $('button.menu');
const openMenu = on => { document.body.classList.toggle('open', on); menu.setAttribute('aria-expanded', on); };
menu.addEventListener('click', () => openMenu(!document.body.classList.contains('open')));
addEventListener('keydown', e => { if (e.key === 'Escape' && document.body.classList.contains('open')) { openMenu(false); menu.focus(); } });

// Every typed word must appear in the product's words
const match = (words, text) => text.toLowerCase().split(/\s+/).filter(Boolean).every(w => words.includes(w) || (w.length > 3 && w.endsWith('s') && words.includes(w.slice(0, -1))));

// Search in the top bar. Enter opens the product when only one matches, otherwise the products page with the search filled in
const find = $('#find'), hits = $('.hits'), root = document.body.dataset.root;
const lookup = q => (window.RMH_SEARCH || []).filter(p => match(p[3], q));
const line = (href, name, note) => { const a = document.createElement('a'), b = document.createElement('b'); a.href = href; b.textContent = name; a.append(b, note); return a; };
const listAll = q => root + 'pages/products.html#q=' + encodeURIComponent(q);
const suggest = () => {
  const q = find.value.trim(), got = q ? lookup(q) : [];
  hits.replaceChildren(...got.slice(0, 6).map(p => line(root + 'products/' + p[0] + '.html', p[1], p[2])));
  if (got.length > 6) hits.append(line(listAll(q), 'See all matches', ''));
  if (q && !got.length) hits.append(line(root + 'pages/contact.html', 'No match found', 'Ask us, we may still be able to get it'));
  hits.hidden = !q;
};
find.addEventListener('input', suggest);
find.addEventListener('focus', suggest);
$('.find').addEventListener('keydown', e => {
  const links = $$('a', hits), q = find.value.trim();
  if (e.key === 'Escape') { hits.hidden = true; find.focus(); }
  if (e.key === 'Enter' && e.target === find && q) { const got = lookup(q); hits.hidden = true; location.href = got.length === 1 ? links[0].href : listAll(q); }
  const d = { ArrowDown: 1, ArrowUp: -1 }[e.key];
  if (d && links.length && !hits.hidden) { e.preventDefault(); (links[links.indexOf(document.activeElement) + d] || find).focus(); }
});
document.addEventListener('click', e => { if (!e.target.closest('.find')) hits.hidden = true; });

// Filters on the all products page
const text = $('#s-text');
if (text) {
  const job = $('#s-job'), cat = $('#s-cat'), brand = $('#s-brand'), hp = $('#s-hp'), cards = $$('.grid .card'), clear = $('#s-clear');
  const run = () => {
    const [lo, hi] = hp.value ? hp.value.split(',').map(Number) : []; let n = 0;
    cards.forEach(c => {
      const d = c.dataset, p = d.hp?.split(',').map(Number);
      const ok = !!(match(d.words, text.value) && (!job.value || d.jobs.split(' ').includes(job.value)) && (!cat.value || d.cat === cat.value)
        && (!brand.value || d.brand === brand.value) && (!hp.value || (p && p[0] <= hi && p[1] >= lo)));
      c.hidden = !ok; n += ok;
    });
    $('.status span').textContent = n && n < cards.length ? 'Products that match' : '';
    clear.hidden = n === cards.length; $('.shop .empty').hidden = n > 0;
  };
  const fromHash = () => { const v = location.hash.slice(1); if (v.startsWith('q=')) { $('.filters').reset(); text.value = decodeURIComponent(v.slice(2)); } else if ([...job.options].some(o => o.value && o.value === v)) { job.value = v; } run(); };
  $('.filters').addEventListener('input', run);
  $('.filters').addEventListener('submit', e => e.preventDefault());
  clear.addEventListener('click', () => { $('.filters').reset(); run(); text.focus(); });
  addEventListener('hashchange', fromHash);
  addEventListener('pageshow', fromHash);
  fromHash();
}

// Floating WhatsApp icon. A mouse shows the message on hover; on a touch screen the first tap shows it and the next one opens the chat
if (window.RMH_WHATSAPP) {
  const chat = document.createElement('a'), say = document.createElement('span');
  chat.className = 'chat'; chat.href = 'https://wa.me/91' + window.RMH_WHATSAPP; chat.target = '_blank'; chat.rel = 'noopener';
  say.innerHTML = '<b>Any doubts?</b>Chat with us on WhatsApp';
  chat.append(say); document.body.append(chat);
  const touch = matchMedia('(hover: none)');
  chat.addEventListener('click', e => { if (touch.matches && !chat.classList.contains('on')) { e.preventDefault(); chat.classList.add('on'); } else chat.classList.remove('on'); });
  document.addEventListener('click', e => { if (!chat.contains(e.target)) chat.classList.remove('on'); });
}

// Generator sizes: phones start with only the first range open, so the page stays short
if (matchMedia('(max-width:900px)').matches) $$('.sizes details').slice(1).forEach(d => d.open = false);
