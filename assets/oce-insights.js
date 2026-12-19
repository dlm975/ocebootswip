/**
 * OCEBOOTS customer insights: first party, no cookies, no consent prompt.
 *
 * Two modes, decided per visitor:
 * - full: everywhere consent isn't needed (NZ, AU, US…). Keeps the journey in
 *   sessionStorage/localStorage so it can follow the shopper across pages.
 * - light: visitors in the EU, EEA, UK and Switzerland (ePrivacy/PECR need consent
 *   before anything is stored on the device for analytics), and anyone whose Shopify
 *   privacy state says analytics isn't allowed. Nothing is stored on the device and
 *   Clarity is not loaded; the journey only covers the page the item was added on,
 *   and Umami (cookieless, anonymous counts) still runs. If a visitor ever gives
 *   analytics consent through Shopify, they get full mode.
 *
 * What it records, per browser tab session (sessionStorage):
 * - the pages a shopper views and the section links/buttons they click
 *   ("index>ceo_picks#2:nike-phantom-…"), the last 30 steps;
 * - which home sections came into view (to see how far people scroll);
 * - which section each product was opened from (localStorage, 14 days).
 *
 * Where it goes:
 * - onto the cart as hidden attributes (underscore names are not shown to the
 *   shopper): _oce_path, _oce_from, _oce_seen. They carry through to the order,
 *   so every order says how its buyer got there. Written when something is added
 *   to the cart, and again on the cart form's checkout submit;
 * - to Microsoft Clarity (custom events and tags) and Umami (events) when their
 *   ids are set in Theme settings > Customer insights;
 * - Shopify.analytics.publish, for any custom pixel that wants it.
 */
(() => {
  const config = readConfig();
  if (!config || config.off) return;

  const SESSION_KEY = 'oce-insights';
  const SOURCE_KEY = 'oce-insights-src';
  const SOURCE_TTL = 14 * 24 * 3600 * 1000;
  const MAX_STEPS = 30;
  const MAX_ATTR = 1200;

  // Light until we know otherwise: memory only
  let full = false;
  const memory = {};
  const store = {
    get(area, key, fallback) {
      if (!full) return memory[`${area}:${key}`] ?? fallback;
      try {
        return JSON.parse(window[area].getItem(key)) ?? fallback;
      } catch {
        return fallback;
      }
    },
    set(area, key, value) {
      if (!full) {
        memory[`${area}:${key}`] = value;
        return;
      }
      try {
        window[area].setItem(key, JSON.stringify(value));
      } catch {}
    },
  };

  let session = store.get('sessionStorage', SESSION_KEY, null) || { steps: [], seen: [] };
  const save = () => store.set('sessionStorage', SESSION_KEY, session);

  /* ---------- naming ---------- */

  const page = pageName();

  function pageName() {
    const t = config.template || 'page';
    if (t === 'index') return 'index';
    if (config.handle) return `${t}:${config.handle}`;
    if (t === 'search') {
      const q = new URLSearchParams(location.search).get('q');
      return q ? `search:${q.slice(0, 30)}` : 'search';
    }
    return t;
  }

  /** The section key from Shopify's wrapper id: shopify-section-template--1__ceo_picks → ceo_picks */
  function sectionOf(el) {
    // The mini PDP popup is rendered inside whichever section loaded it first: name it for what it is
    if (el.closest('[data-wlq]')) return 'mini_pdp';
    const wrapper = el.closest('.shopify-section, [id^="shopify-section-"]');
    if (!wrapper) {
      if (el.closest('dialog, .dialog-modal, [role="dialog"]')) return 'popup';
      return 'page';
    }
    const id = wrapper.id.replace(/^shopify-section-/, '');
    const key = id.includes('__') ? id.split('__').pop() : id;
    return key.replace(/_main$/, '').replace(/^(main|ecom)[-_]/, '') || 'section';
  }

  function productOf(target) {
    const opener = target.closest('[data-wlq-open]');
    if (opener?.dataset.wlqOpen) return opener.dataset.wlqOpen.split(',')[0].trim();
    const handled = target.closest('[data-product-handle]');
    if (handled?.dataset.productHandle) return handled.dataset.productHandle;
    const link = target.closest('a[href*="/products/"]');
    const match = link?.getAttribute('href').match(/\/products\/([^/?#]+)/);
    return match ? decodeURIComponent(match[1]) : '';
  }

  function labelOf(target) {
    const raw =
      target.getAttribute('aria-label') ||
      target.dataset.insightsLabel ||
      target.getAttribute('title') ||
      target.innerText ||
      target.textContent ||
      target.getAttribute('href') ||
      '';
    return raw.replace(/\s+/g, ' ').trim().slice(0, 40);
  }

  function positionOf(target, section) {
    const item = target.closest('li, [data-index], .swiper-slide, [role="listitem"]');
    if (!item || !section.contains(item)) return 0;
    if (item.dataset.index) return Number(item.dataset.index) + 1 || 0;
    return [...item.parentElement.children].indexOf(item) + 1;
  }

  /* ---------- outputs ---------- */

  function send(name, data) {
    try {
      window.Shopify?.analytics?.publish?.(`oce_${name}`, data);
    } catch {}
    try {
      if (typeof window.clarity === 'function') {
        window.clarity('event', `${name}:${data.section || data.page || ''}`.slice(0, 60));
      }
    } catch {}
    try {
      window.umami?.track?.(name, data);
    } catch {}
  }

  function tag(key, value) {
    try {
      if (typeof window.clarity === 'function') window.clarity('set', key, value);
    } catch {}
  }

  /* ---------- which mode ---------- */

  const CONSENT_COUNTRIES = new Set(
    'AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE IS LI NO GB UK CH GG JE IM GI'.split(' ')
  );

  function decide() {
    const privacy = window.Shopify?.customerPrivacy;
    const consent = privacy?.currentVisitorConsent?.() || {};
    if (consent.analytics === 'yes') return true;
    if (consent.analytics === 'no') return false;
    if (privacy?.analyticsProcessingAllowed && !privacy.analyticsProcessingAllowed()) return false;
    const region = String(privacy?.getRegion?.() || '').slice(0, 2).toUpperCase();
    if (CONSENT_COUNTRIES.has(region)) return false;
    if (CONSENT_COUNTRIES.has(String(config.country || '').toUpperCase())) return false;
    // Unknown location: only full when Shopify's privacy API answered
    return Boolean(privacy && region);
  }

  function upgrade() {
    if (full) return;
    full = true;
    // Carry what this page recorded into the stored session
    const stored = store.get('sessionStorage', SESSION_KEY, null);
    if (stored) {
      stored.steps = [...stored.steps, ...session.steps.filter((x, i) => i > 0 || stored.steps.at(-1) !== x)].slice(-MAX_STEPS);
      stored.seen = [...new Set([...stored.seen, ...session.seen])];
      session = stored;
    }
    save();
    const sources = memory[`localStorage:${SOURCE_KEY}`];
    if (sources) store.set('localStorage', SOURCE_KEY, prune({ ...store.get('localStorage', SOURCE_KEY, {}), ...sources }));
    if (config.clarity) {
      loadClarity(config.clarity);
      tag('page_type', config.template || 'page');
      for (const name of session.seen) tag('saw_section', name);
    }
  }

  function loadClarity(id) {
    window.clarity =
      window.clarity ||
      function () {
        (window.clarity.q = window.clarity.q || []).push(arguments);
      };
    const script = document.createElement('script');
    script.async = true;
    script.src = `https://www.clarity.ms/tag/${encodeURIComponent(id)}`;
    const start = () => document.head.append(script);
    if (document.readyState === 'complete') start();
    else window.addEventListener('load', start, { once: true });
  }

  function resolveMode() {
    const settle = () => decide() && upgrade();
    if (window.Shopify?.customerPrivacy) return settle();
    let done = false;
    const once = () => {
      if (!done) {
        done = true;
        settle();
      }
    };
    try {
      window.Shopify?.loadFeatures?.([{ name: 'consent-tracking-api', version: '0.1' }], once);
    } catch {}
    setTimeout(once, 3000);
  }

  // A consent choice made later on (if a banner is ever added) takes effect straight away
  document.addEventListener('visitorConsentCollected', () => decide() && upgrade());

  /* ---------- the path ---------- */

  function step(text) {
    if (session.steps[session.steps.length - 1] === text) return;
    session.steps.push(text);
    if (session.steps.length > MAX_STEPS) session.steps.splice(0, session.steps.length - MAX_STEPS);
    save();
  }

  if (!session.landing) {
    session.landing = page;
    session.referrer = refHost();
    save();
  }
  step(page);
  resolveMode();
  tag('page_type', config.template || 'page');

  function refHost() {
    try {
      const host = new URL(document.referrer).hostname.replace(/^www\./, '');
      return host && host !== location.hostname.replace(/^www\./, '') ? host : '';
    } catch {
      return '';
    }
  }

  /* ---------- clicks ---------- */

  const CLICKABLE = 'a[href], button, [role="button"], summary, input[type="submit"], label[for]';

  document.addEventListener(
    'click',
    (event) => {
      const target = event.target.closest?.(CLICKABLE);
      if (!target) return;
      const wrapper = target.closest('.shopify-section, [id^="shopify-section-"]') || document.body;
      const section = sectionOf(target);
      const product = productOf(target);
      const position = positionOf(target, wrapper);
      const label = product || labelOf(target);
      if (!label) return;

      step(`${page}>${section}${position ? `#${position}` : ''}:${label}`);
      if (product) {
        const sources = store.get('localStorage', SOURCE_KEY, {});
        sources[product] = { s: `${section}@${config.template || 'page'}`, t: Date.now() };
        store.set('localStorage', SOURCE_KEY, prune(sources));
      }
      tag('clicked_section', section);
      send('section_click', {
        section,
        page: config.template || 'page',
        target: label,
        position: position || undefined,
        product: product || undefined,
      });
    },
    { capture: true, passive: true }
  );

  function prune(sources) {
    const now = Date.now();
    const kept = Object.entries(sources)
      .filter(([, v]) => v && now - v.t < SOURCE_TTL)
      .sort((a, b) => b[1].t - a[1].t)
      .slice(0, 40);
    return Object.fromEntries(kept);
  }

  /* ---------- how far down the home page ---------- */

  if (config.template === 'index' && 'IntersectionObserver' in window) {
    const wrappers = [...document.querySelectorAll('main .shopify-section, main [id^="shopify-section-"]')].filter(
      (el) => el.offsetHeight > 40
    );
    const timers = new Map();
    let deepest = -1;
    const observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          const el = entry.target;
          if (entry.isIntersecting) {
            // Seen = at least 40% of it (or 40% of the screen) for a full second
            timers.set(
              el,
              setTimeout(() => {
                observer.unobserve(el);
                const name = sectionOf(el);
                const index = wrappers.indexOf(el);
                if (index > deepest) deepest = index;
                if (!session.seen.includes(name)) {
                  session.seen.push(name);
                  save();
                }
                tag('saw_section', name);
              }, 1000)
            );
          } else {
            clearTimeout(timers.get(el));
          }
        }
      },
      { threshold: [0, 0.4] }
    );
    for (const el of wrappers) observer.observe(el);

    // One event per home visit with the deepest section reached (keeps Umami's quota small)
    let reported = false;
    const report = () => {
      if (reported || deepest < 0) return;
      reported = true;
      send('home_depth', {
        deepest: sectionOf(wrappers[deepest]),
        depth: `${deepest + 1}/${wrappers.length}`,
        page: 'index',
      });
    };
    window.addEventListener('pagehide', report);
    document.addEventListener('visibilitychange', () => {
      if (document.visibilityState === 'hidden') report();
    });
  }

  /* ---------- onto the cart (and so the order) ---------- */

  function trim(text) {
    if (text.length <= MAX_ATTR) return text;
    return `…${text.slice(text.length - MAX_ATTR + 1)}`;
  }

  function attributes(cartHandles) {
    const sources = prune(store.get('localStorage', SOURCE_KEY, {}));
    const from = (cartHandles || [])
      .filter((h) => sources[h])
      .map((h) => `${h}=${sources[h].s}`)
      .join(', ');
    const lead = `landed ${session.landing}${session.referrer ? ` from ${session.referrer}` : ''}`;
    const attrs = {
      _oce_path: trim(`${lead} › ${session.steps.join(' › ')}`),
      _oce_seen: session.seen.join(', ').slice(0, 400),
      _oce_mode: full ? 'full' : 'light (EU/UK: this page only)',
    };
    if (from) attrs._oce_from = from.slice(0, MAX_ATTR);
    return attrs;
  }

  let pending = null;
  async function flush() {
    pending ??= (async () => {
      try {
        const cart = await fetch('/cart.js', { headers: { Accept: 'application/json' } }).then((r) => r.json());
        const handles = [...new Set((cart.items || []).map((i) => i.handle))];
        if (!handles.length) return;
        const attrs = attributes(handles);
        const current = cart.attributes || {};
        if (Object.entries(attrs).every(([k, v]) => current[k] === v)) return;
        await fetch('/cart/update.js', {
          method: 'POST',
          keepalive: true,
          headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
          body: JSON.stringify({ attributes: attrs }),
        });
      } catch {}
    })().finally(() => {
      pending = null;
    });
    return pending;
  }

  document.addEventListener('cart:update', (event) => {
    const data = event.detail?.data || {};
    if (data.didError) return;
    // The same event name covers quantity changes in the cart: only count real adds
    if (/cart-items|cart-drawer/.test(data.source || '')) return flush();
    step(`${page}>added`);
    tag('added_to_cart', 'yes');
    try {
      if (typeof window.clarity === 'function') window.clarity('upgrade', 'add_to_cart');
    } catch {}
    send('add_to_cart', { page: config.template || 'page', section: event.target instanceof Element ? sectionOf(event.target) : 'page' });
    flush();
  });

  // Checkout from the cart page or drawer: the attributes ride along in the form post itself
  document.addEventListener(
    'submit',
    (event) => {
      const form = event.target;
      if (!(form instanceof HTMLFormElement) || !/\/cart\/?$/.test(new URL(form.action, location.href).pathname)) return;
      step(`${page}>checkout`);
      // _oce_from was written when each item went in; only the path and sections seen are refreshed here
      const attrs = attributes([]);
      for (const [key, value] of Object.entries(attrs)) {
        let input = form.querySelector(`input[name="attributes[${key}]"]`);
        if (!input) {
          input = document.createElement('input');
          input.type = 'hidden';
          input.name = `attributes[${key}]`;
          form.append(input);
        }
        input.value = value;
      }
    },
    true
  );

  window.OceInsights = { flush, step, send };

  function readConfig() {
    try {
      return JSON.parse(document.getElementById('oce-insights-config')?.textContent || 'null');
    } catch {
      return null;
    }
  }
})();
