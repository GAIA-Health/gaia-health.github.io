/**
 * iPhone reader bar: a slim, dismissible bottom bar on blog posts that appears
 * after the reader has settled in (30s) and links, in the same tab, to the
 * product lander that matches the post. Internal link only, never the App Store.
 *
 * Loaded per post as:
 *   <script defer src="/js/app-bar.js" data-lander="/pregnancy-tracker.html"></script>
 *
 * Kill switch: set ENABLED to false. Per page view: ?appbar=off disables it,
 * ?appbar=now shows it at once and skips the iPhone check and the timer (QA only;
 * consent banner, dismissal and hide rules still apply).
 *
 * GA4 events (distinct names, no custom dimensions needed): app_bar_shown,
 * app_bar_tap, app_bar_dismiss, each with page_path.
 */
(function () {
  'use strict';

  var ENABLED = true;

  // Capture synchronously: currentScript is null once the script has run.
  var script = document.currentScript;
  var lander = script && script.dataset ? script.dataset.lander : '';

  var DELAY_SECONDS = 30;          // matches the engaged_reader threshold
  var DISMISS_DAYS = 30;
  var DISMISS_KEY = 'appBarDismissedAt';

  var LINES = {
    '/apple-watch-cycle-tracking.html': 'Your wearable already knows your cycle. See what it means.',
    '/fertility-tracker.html': 'Track fertility from your wearable, without the morning thermometer.',
    '/pregnancy-tracker.html': 'Pregnancy mode keeps your sleep, mood and symptoms connected.',
    '/switch-from-flo.html': 'Switching trackers? Bring your Flo history in one screenshot.',
    '/mood-tracker.html': 'Track your mood with your cycle day beside it.',
    '/menopause-tracker.html': 'Track sleep, hot flashes and mood after periods stop.',
    '/perimenopause-tracker.html': 'Track hot flashes, sleep, mood and cycle changes.',
    '/irregular-periods-tracker.html': 'Get predictions that learn from your own irregular cycles.',
    '/hormone-monitor-import.html': 'Bring your Mira or Inito readings into {brand}.',
    '/prediction-accuracy.html': 'See how {brand}’s cycle predictions work.',
    '/partner-sharing.html': 'Share your cycle with your partner on your terms.',
    '/ivf-tracker.html': 'Track IVF alongside the rest of your health.',
    '/pmdd-tracker.html': 'Chart PMDD mood and symptoms day by day.',
    '/iud-cycle-tracking.html': 'Track your cycle without a period to anchor it.',
    '/cycle-syncing-app.html': 'Try cycle syncing built around your own patterns.'
  };

  if (!ENABLED || !lander || !Object.prototype.hasOwnProperty.call(LINES, lander)) return;

  var mode = '';
  try { mode = new URLSearchParams(location.search).get('appbar') || ''; } catch (e) { /* ignore */ }
  if (mode === 'off') return;
  var now = mode === 'now';

  if (!now && !/iPhone|iPod/.test(navigator.userAgent)) return;
  if (window.matchMedia && !window.matchMedia('(max-width: 767px)').matches) return;

  function readDismissed() {
    try {
      var t = parseInt(localStorage.getItem(DISMISS_KEY), 10);
      return isFinite(t) ? t : 0;
    } catch (e) { return 0; }
  }
  function writeDismissed() {
    try { localStorage.setItem(DISMISS_KEY, String(Date.now())); } catch (e) { /* private mode */ }
  }
  if (Date.now() - readDismissed() < DISMISS_DAYS * 86400000) return;

  function track(name) {
    if (typeof window.gtag === 'function') {
      window.gtag('event', name, { page_path: location.pathname });
    }
  }

  var bar = null;
  var timerDone = now;
  var dismissed = false;
  var shownOnce = false;
  var inputFocused = false;
  var blocking = new Set(); // .blog-cta-box / footer elements currently in view

  function consentUp() {
    var b = document.getElementById('cookie-consent-banner');
    if (!b) return false;
    return !!(b.offsetWidth || b.offsetHeight || b.getClientRects().length);
  }

  function update() {
    if (!bar || dismissed) return;
    var want = timerDone && !consentUp() && blocking.size === 0 && !inputFocused;
    if (want) {
      if (!bar.classList.contains('is-visible')) {
        bar.classList.add('is-visible');
        if (!shownOnce) { shownOnce = true; track('app_bar_shown'); }
      }
    } else if (bar.classList.contains('is-visible')) {
      bar.classList.remove('is-visible');
    }
  }

  function build(brand) {
    var el = document.createElement('div');
    el.className = 'app-bar';
    el.setAttribute('role', 'complementary');
    el.setAttribute('aria-label', 'About ' + brand);

    var a = document.createElement('a');
    a.className = 'app-bar-link';
    a.href = lander;

    var label = document.createElement('span');
    label.className = 'app-bar-brand';
    label.textContent = brand;

    var pill = document.createElement('span');
    pill.className = 'app-bar-pill';
    pill.textContent = 'See how';

    var text = document.createElement('span');
    text.className = 'app-bar-text';
    text.textContent = LINES[lander].replace(/\{brand\}/g, brand);

    a.appendChild(label);
    a.appendChild(pill);
    a.appendChild(text);
    a.addEventListener('click', function () { track('app_bar_tap'); });

    var x = document.createElement('button');
    x.className = 'app-bar-dismiss';
    x.type = 'button';
    x.setAttribute('aria-label', 'Dismiss');
    x.textContent = '×';
    x.addEventListener('click', function () {
      dismissed = true;
      writeDismissed();
      track('app_bar_dismiss');
      el.classList.remove('is-visible');
      setTimeout(function () { if (el.parentNode) el.parentNode.removeChild(el); }, 400);
    });

    el.appendChild(a);
    el.appendChild(x);
    return el;
  }

  function startWatchers() {
    // Hide while any existing ask (or the footer) is on screen. The bottom margin
    // makes them count as "in view" just before they would slide under the bar.
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (en.isIntersecting) blocking.add(en.target);
          else blocking.delete(en.target);
        });
        update();
      }, { rootMargin: '0px 0px 96px 0px' });
      var targets = document.querySelectorAll('.blog-cta-box, footer');
      for (var i = 0; i < targets.length; i++) io.observe(targets[i]);
    }

    function isField(t) {
      return t && (t.tagName === 'TEXTAREA' ||
        (t.tagName === 'INPUT' && !/^(button|submit|checkbox|radio|reset|image|file|range|color)$/i.test(t.type)));
    }
    document.addEventListener('focusin', function (e) {
      if (isField(e.target)) { inputFocused = true; update(); }
    });
    document.addEventListener('focusout', function () { inputFocused = false; update(); });

    // Wait for the consent banner to go away.
    new MutationObserver(update).observe(document.body, { childList: true });
  }

  function start(brand) {
    bar = build(brand);
    document.body.appendChild(bar);
    startWatchers();

    if (timerDone) {
      // Let the hidden state paint first so the slide-up transition runs.
      requestAnimationFrame(function () { requestAnimationFrame(update); });
      return;
    }
    var seconds = 0;
    var tick = setInterval(function () {
      if (document.hidden) return;
      seconds += 1;
      if (seconds >= DELAY_SECONDS) {
        clearInterval(tick);
        timerDone = true;
        update();
      }
    }, 1000);
  }

  // The product name lives in one file only. No brand, no bar.
  import('/js/brand.js').then(function (m) {
    if (!m || !m.BRAND) return;
    if (document.body) start(m.BRAND);
    else document.addEventListener('DOMContentLoaded', function () { start(m.BRAND); });
  }).catch(function () { /* import failed: stay hidden */ });
})();
