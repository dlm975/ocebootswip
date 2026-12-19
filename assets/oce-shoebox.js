/*
  The shoebox label (blocks/shoebox-label.liquid) and the DHL arrival date (<oce-eta>, used by the
  label's stamp and blocks/delivery-estimate.liquid). Loaded on every page (snippets/scripts.liquid)
  so the elements also work where product markup is brought in later, like the quick add window.
  The visitor's size system is set on <html data-oce-sys> before the page draws (scripts.liquid).
*/
(function () {
  if (customElements.get('oce-eta')) return;

  var TZ = 'Pacific/Auckland';

  /* Now in New Zealand: the date (at UTC noon, so adding days never trips over DST) and the hour */
  function nzNow() {
    var parts = {};
    new Intl.DateTimeFormat('en-GB', {
      timeZone: TZ, year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', hourCycle: 'h23'
    }).formatToParts(new Date()).forEach(function (p) { parts[p.type] = p.value; });
    return { date: new Date(Date.UTC(+parts.year, +parts.month - 1, +parts.day, 12)), hour: +parts.hour };
  }

  function addBusinessDays(start, n, closed) {
    var d = new Date(start);
    while (n > 0) {
      d.setUTCDate(d.getUTCDate() + 1);
      var wd = d.getUTCDay();
      if (wd !== 0 && wd !== 6 && !closed[d.toISOString().slice(0, 10)]) n--;
    }
    return d;
  }

  function parseZones(text) {
    var map = {};
    text.split(/\r?\n/).forEach(function (line) {
      var cols = line.split('|');
      var days = parseInt(cols[1], 10);
      if (cols.length < 2 || isNaN(days)) return;
      cols[0].trim().split(/[\s,]+/).forEach(function (code) {
        if (code) map[code.toUpperCase()] = days;
      });
    });
    return map;
  }

  class OceEta extends HTMLElement {
    connectedCallback() {
      var zonesEl = this.querySelector('[data-zones]');
      if (!zonesEl) return;
      var zones = parseZones(zonesEl.textContent || '');
      var transit = zones[(this.dataset.country || '').toUpperCase()];
      if (transit == null) transit = zones['*'];
      if (transit == null) return;

      var closed = {};
      var closedEl = this.querySelector('[data-closed]');
      (closedEl ? closedEl.textContent : '').split(/[\s,]+/).forEach(function (s) {
        if (/^\d{4}-\d{2}-\d{2}$/.test(s)) closed[s] = true;
      });

      var now = nzNow();
      var cutoff = parseInt(this.dataset.cutoff, 10);
      var dispatch = !isNaN(cutoff) && now.hour >= cutoff ? 2 : 1;
      var arrive = addBusinessDays(now.date, dispatch + transit, closed);

      var self = this;
      function fill(sel, text) {
        var el = self.querySelector(sel);
        if (el) el.textContent = text;
      }
      function fmt(opts) {
        return new Intl.DateTimeFormat('en-GB', Object.assign({ timeZone: 'UTC' }, opts)).format(arrive);
      }
      fill('[data-day]', arrive.getUTCDate());
      fill('[data-date]', fmt({ weekday: 'long' }));
      /* The shoebox label's stamp: THU / 24 / DEC */
      fill('[data-wk]', fmt({ weekday: 'short' }).toUpperCase());
      fill('[data-mon]', fmt({ month: 'short' }).toUpperCase());
      /* The cart ribbon: Wed 23 Dec */
      fill('[data-wks]', fmt({ weekday: 'short' }));
      fill('[data-mons]', fmt({ month: 'short' }));
      var lead = this.querySelector('[data-lead]');
      this.setAttribute('role', 'note');
      this.setAttribute(
        'aria-label',
        (lead ? lead.textContent.replace('*', '').trim() : 'Arrives') + ' ' + fmt({ weekday: 'long', day: 'numeric', month: 'long' })
      );
      this.hidden = false;
    }
  }

  customElements.define('oce-eta', OceEta);
})();

(function () {
  if (customElements.get('oce-shoebox')) return;

  var SYSTEMS = ['us', 'uk', 'eu'];

  function setSystem(sys) {
    document.documentElement.dataset.oceSys = sys;
    try {
      localStorage.setItem('csh-size-system', sys);
    } catch (e) {}
    document.querySelectorAll('.sbx__sys button').forEach(function (b) {
      b.setAttribute('aria-pressed', String(b.dataset.sys === sys));
    });
    document.dispatchEvent(new CustomEvent('size-system:change', { detail: sys }));
  }

  /* For other switches (the floating buy bar's size sheet) */
  window.OceSizeSystem = { set: setSystem };

  class OceShoebox extends HTMLElement {
    connectedCallback() {
      var self = this;
      var sys = document.documentElement.dataset.oceSys;
      if (SYSTEMS.indexOf(sys) < 0) sys = 'us';
      this.querySelectorAll('.sbx__sys button').forEach(function (b) {
        b.setAttribute('aria-pressed', String(b.dataset.sys === sys));
      });

      /* Smallest size first */
      var row = this.querySelector('.sbx__sizes');
      if (row) {
        Array.from(row.children)
          .sort(function (a, b) {
            return parseFloat(a.dataset.us) - parseFloat(b.dataset.us);
          })
          .forEach(function (el) {
            row.appendChild(el);
          });
      }

      this.syncChosen();

      this.addEventListener('click', function (e) {
        var sysBtn = e.target.closest('[data-sys]');
        if (sysBtn) {
          setSystem(sysBtn.dataset.sys);
          return;
        }
        var size = e.target.closest('.sbx__size');
        if (size && !size.disabled) self.choose(size);
      });

      /* Arrow keys move along the sizes */
      this.addEventListener('keydown', function (e) {
        var size = e.target.closest && e.target.closest('.sbx__size');
        if (!size || (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft')) return;
        var all = Array.from(self.querySelectorAll('.sbx__size:not([disabled])'));
        var next = all[all.indexOf(size) + (e.key === 'ArrowRight' ? 1 : -1)];
        if (next) {
          e.preventDefault();
          next.focus();
          self.choose(next);
        }
      });

      /* Add to cart before a size is chosen: point at the sizes instead */
      this._guard = function (e) {
        if (self.dataset.chosen === 'true') return;
        var atc = e.target.closest && e.target.closest('.product-form-buttons .add-to-cart-button, .psb__atc');
        if (!atc || atc.closest('.psb')) return;
        e.preventDefault();
        e.stopImmediatePropagation();
        self.nudge();
      };
      document.addEventListener('click', this._guard, true);

      /* A size chosen elsewhere (the floating buy bar) shows here too */
      this._follow = function (e) {
        var select = e.target;
        if (!(select instanceof HTMLSelectElement)) return;
        if (!select.closest('variant-picker[data-template-product-match="true"]')) return;
        var option = select.options[select.selectedIndex];
        if (option && option.dataset.optionValueId) self.show(option.dataset.optionValueId);
      };
      document.addEventListener('change', this._follow);

      /* The sizes always on one line: refit when the label's width or the size system changes */
      this._fitW = -1;
      this._fit = function () {
        self.fit();
      };
      this._ro = new ResizeObserver(function () {
        if (self.clientWidth !== self._fitW) self.fit();
      });
      this._ro.observe(this);
      document.addEventListener('size-system:change', this._fit);
      if (document.fonts && document.fonts.ready) document.fonts.ready.then(this._fit);
    }

    disconnectedCallback() {
      document.removeEventListener('click', this._guard, true);
      document.removeEventListener('change', this._follow);
      document.removeEventListener('size-system:change', this._fit);
      if (this._ro) this._ro.disconnect();
    }

    /* Shrink the size numbers just enough to keep them on one line. Measured at the label's full
       size, with room kept for the widest UK / EU stack, so choosing a size never refits. */
    fit() {
      this._fitW = this.clientWidth;
      var row = this.querySelector('.sbx__sizes');
      if (!row || row.hidden) return;
      var box = row.parentElement;
      row.style.removeProperty('--sbx-fit');
      var cs = getComputedStyle(box);
      var avail = box.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
      var nums = row.querySelectorAll('.sbx__num');
      if (!nums.length || avail <= 0) return;
      var first = row.querySelector('.sbx__size');
      var base = parseFloat(getComputedStyle(first).fontSize);
      var width = 0;
      nums.forEach(function (n) {
        width += n.getBoundingClientRect().width;
      });
      var stack = 0;
      row.querySelectorAll('.sbx__with > span').forEach(function (n) {
        stack = Math.max(stack, n.scrollWidth);
      });
      var gap = parseFloat(getComputedStyle(row).columnGap) || 0;
      var room = avail - gap * (nums.length - 1) - stack - 4;
      if (width > room) {
        row.style.setProperty('--sbx-fit', Math.max(16, Math.floor((base * room) / width)) + 'px');
      }
    }

    syncChosen() {
      document.documentElement.classList.toggle('sbx-unchosen', this.dataset.chosen !== 'true');
    }

    /* Mark a size chosen on the label (no request) */
    show(id) {
      var size = this.querySelector('.sbx__size[data-ov="' + id + '"]');
      if (!size) return;
      this.querySelectorAll('.sbx__size').forEach(function (b) {
        b.setAttribute('aria-pressed', String(b === size));
      });
      this.querySelectorAll('[data-hint] [data-for]').forEach(function (s) {
        s.hidden = s.dataset.for !== id;
      });
      this.dataset.chosen = 'true';
      this.syncChosen();
    }

    /* Add to cart shows the new size and price at once; the product's own update (a request)
       then redraws it with the same values */
    preview(size) {
      var full = size.dataset.full;
      var btn = document.querySelector('.product-form-buttons .oce-tc');
      if (!btn || !full) return;
      var sizeEl = btn.querySelector('.oce-tc__size');
      if (sizeEl && full.indexOf('US ') > -1) {
        sizeEl.replaceChildren();
        full.split(' - ').forEach(function (part) {
          part = part.trim();
          var span = document.createElement('span');
          span.className = 'sbx-s';
          span.dataset.s = part.split(' ')[0].toLowerCase();
          span.textContent = part.replace(' 1/3', '⅓').replace(' 2/3', '⅔').replace(' 1/2', '½');
          sizeEl.append(span);
        });
      }
      var priceEl = btn.querySelector('.oce-tc__price');
      if (priceEl && size.dataset.price) priceEl.textContent = size.dataset.price;
    }

    choose(size) {
      var id = size.dataset.ov;
      this.show(id);
      this.preview(size);

      /* The product's own size grid does the rest */
      var item = document.querySelector(
        'variant-picker[data-template-product-match="true"] .size-grid__item[data-option-value-id="' + id + '"]'
      );
      if (item) {
        item.click();
        return;
      }
      var option = document.querySelector(
        'variant-picker[data-template-product-match="true"] [data-option-value-id="' + id + '"]'
      );
      if (option instanceof HTMLOptionElement) {
        var select = option.closest('select');
        Array.from(select.options).forEach(function (o) {
          o.selected = o === option;
          o.toggleAttribute('selected', o === option);
        });
        select.dispatchEvent(new Event('change', { bubbles: true }));
      } else if (option instanceof HTMLInputElement) {
        option.checked = true;
        option.dispatchEvent(new Event('change', { bubbles: true }));
      }
    }

    nudge() {
      var row = this.querySelector('.sbx__sizes');
      if (!row) return;
      row.scrollIntoView({ block: 'center', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
      this.classList.remove('sbx--nudge');
      void this.offsetWidth;
      this.classList.add('sbx--nudge');
      var first = row.querySelector('.sbx__size:not([disabled])');
      if (first) first.focus({ preventScroll: true });
    }
  }

  customElements.define('oce-shoebox', OceShoebox);
})();
