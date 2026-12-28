// What is wrong with the page as it stands on this screen. Returns plain facts, no opinion.
(lang) => {
  const out = { w: innerWidth, h: innerHeight, title: document.title, htmlLang: document.documentElement.lang, dir: getComputedStyle(document.documentElement).direction };
  const text = (document.body.innerText || '').replace(/\s+/g, ' ').trim();
  out.chars = text.length;
  const seen = (e) => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && Number(s.opacity) > 0.05; };
  const say = (e) => { const t = (e.innerText || e.getAttribute('aria-label') || e.alt || '').replace(/\s+/g, ' ').trim().slice(0, 70); return `${e.tagName.toLowerCase()}${e.id ? '#' + e.id : ''}${typeof e.className === 'string' && e.className ? '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.') : ''} "${t}"`; };
  const all = [...document.body.querySelectorAll('*')].filter(seen);
  out.sideways = Math.max(0, document.documentElement.scrollWidth - document.documentElement.clientWidth);
  const clipped = (e) => { for (let p = e.parentElement; p && p !== document.body; p = p.parentElement) { const s = getComputedStyle(p); if (/hidden|auto|scroll|clip/.test(s.overflowX)) return true; } return false; };
  if (out.sideways > 1) out.wide = all.filter((e) => { const r = e.getBoundingClientRect(); return (r.right > innerWidth + 2 || r.left < -2) && !clipped(e); }).slice(0, 5).map(say);
  // Text cut off: a box that hides what does not fit, without an ellipsis
  out.cut = all.filter((e) => e.children.length === 0 && (e.textContent || '').trim().length > 2 && !/^(script|style|option|svg|path|text|tspan)$/i.test(e.tagName) && (() => { const s = getComputedStyle(e); return (/hidden|clip/.test(s.overflowX) && e.scrollWidth > e.clientWidth + 3 && s.textOverflow !== 'ellipsis' && e.clientWidth > 2) || (/hidden|clip/.test(s.overflowY) && e.scrollHeight > e.clientHeight + 6 && e.clientHeight > 4 && s.webkitLineClamp === 'none'); })()).slice(0, 8).map(say);
  // Words that run past the edge of the screen
  out.off = all.filter((e) => e.children.length === 0 && (e.textContent || '').trim().length > 2 && !clipped(e) && (() => { const r = e.getBoundingClientRect(); return r.right > innerWidth + 3 || r.left < -3; })() && getComputedStyle(e).position !== 'absolute').slice(0, 6).map(say);
  const press = all.filter((e) => e.matches('a[href],button,input:not([type=hidden]),select,textarea,[role=button]'));
  out.controls = press.length;
  out.small = press.filter((e) => { const r = e.getBoundingClientRect(); const inText = e.tagName === 'A' && getComputedStyle(e).display === 'inline'; return !inText && (r.width < 24 || r.height < 24); }).slice(0, 8).map((e) => { const r = e.getBoundingClientRect(); return `${say(e)} ${Math.round(r.width)}x${Math.round(r.height)}`; });
  out.under44 = press.filter((e) => { const r = e.getBoundingClientRect(); return !(e.tagName === 'A' && getComputedStyle(e).display === 'inline') && r.height < 44; }).length;
  out.noName = press.filter((e) => !(e.innerText || '').trim() && !e.getAttribute('aria-label') && !e.getAttribute('aria-labelledby') && !e.getAttribute('title') && !(e.labels && e.labels.length) && !e.querySelector('img[alt]:not([alt=""]),svg title') && !e.getAttribute('placeholder')).slice(0, 6).map(say);
  out.zoomInputs = press.filter((e) => e.matches('input,select,textarea') && parseFloat(getComputedStyle(e).fontSize) < 16).slice(0, 5).map((e) => `${say(e)} ${getComputedStyle(e).fontSize}`);
  out.tinyText = all.filter((e) => e.children.length === 0 && (e.textContent || '').trim().length > 3 && parseFloat(getComputedStyle(e).fontSize) < 11).slice(0, 5).map((e) => `${say(e)} ${getComputedStyle(e).fontSize}`);
  out.brokenImages = [...document.images].filter((i) => i.complete && i.naturalWidth === 0 && i.currentSrc).slice(0, 6).map((i) => i.currentSrc.slice(-80));
  // The other language left on the page
  const leaves = all.filter((e) => e.children.length === 0 && !/^(script|style)$/i.test(e.tagName) && (e.textContent || '').trim().length > 3 && !e.closest('[lang]:not(html):not(body):not(div)'));
  if (lang === 'ar') out.otherLanguage = leaves.filter((e) => !/[\u0600-\u06ff]/.test(e.textContent) && /[a-z]{4,}\s+[a-z]{3,}/i.test(e.textContent)).slice(0, 8).map(say);
  else out.otherLanguage = leaves.filter((e) => /[\u0600-\u06ff]{3,}/.test(e.textContent) && !/^(العربية|عربي|بسيط|بوسطة|حنون)$/.test(e.textContent.trim())).slice(0, 8).map(say);
  out.leftovers = (text.match(/\bundefined\b|\bNaN\b|\[object|\bnull\b|lorem ipsum|\{\{|\$\{|\bTODO\b/g) || []).slice(0, 5);
  out.links = [...new Set([...document.querySelectorAll('a[href]')].map((a) => a.href))].slice(0, 200);
  out.deadAnchors = [...document.querySelectorAll('a[href^="#"]')].filter((a) => a.getAttribute('href').length > 1 && !document.getElementById(decodeURIComponent(a.getAttribute('href').slice(1)))).slice(0, 5).map(say);
  return out;
}
