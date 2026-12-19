/* پاپ‌آپ بزرگ تمام‌صفحه یکتانت
 * هر ۳ بار بازدید از سایت (هر صفحه‌ای که این فایل را لود کند) یک‌بار ظاهر می‌شود.
 */
(function() {
  var KEY = 'hb_ad_views';
  var SHOWN_KEY = 'hb_ad_shown_session';

  // ۱) شمارش بازدید
  var views = 0;
  try {
    views = parseInt(localStorage.getItem(KEY), 10) || 0;
  } catch(e) {}
  views += 1;
  try { localStorage.setItem(KEY, String(views)); } catch(e) {}

  // ۲) اگر این بار نوبت نمایش نبود، هیچ کاری نکن
  if (views % 3 !== 0) return;

  // ۳) جلوگیری از نمایش چندباره در همان بازدید (در صورت SPA بودن یا رفرش سریع)
  try {
    if (sessionStorage.getItem(SHOWN_KEY)) return;
  } catch(e) {}

  // ۴) ساخت مارک‌آپ پاپ‌آپ
  var overlay = document.createElement('div');
  overlay.className = 'ad-interstitial';
  overlay.id = 'adInterstitial';
  overlay.setAttribute('role', 'dialog');
  overlay.setAttribute('aria-label', 'تبلیغات');
  overlay.innerHTML =
    '<div class="ad-interstitial-card">' +
      '<div class="ad-interstitial-header">' +
        '<span>🎯 پیشنهاد ویژه</span>' +
        '<button type="button" class="ad-interstitial-close" id="adInterstitialClose" aria-label="بستن تبلیغ">✕</button>' +
      '</div>' +
      '<div class="ad-interstitial-body">' +
        '<span class="ad-tag">تبلیغات</span>' +
        '<div id="pos-analysis-49631-popup"></div>' +
      '</div>' +
    '</div>';

  // ۵) درج در انتهای بدنه، پس از لود کامل
  function mount() {
    if (document.body) {
      document.body.appendChild(overlay);
      document.body.classList.add('no-scroll');

      // بستن با دکمه ✕
      var closeBtn = document.getElementById('adInterstitialClose');
      if (closeBtn) closeBtn.addEventListener('click', closeAd);

      // بستن با کلیک روی پس‌زمینه (اختیاری - برای تجربه بهتر کاربر فعال است)
      overlay.addEventListener('click', function(e) {
        if (e.target === overlay) closeAd();
      });

      // بستن با کلید Escape
      document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') closeAd();
      });

      // بعد از ۳ ثانیه از لود، پاپ‌آپ را نمایش بده
      setTimeout(function() {
        overlay.classList.add('show');
        try { sessionStorage.setItem(SHOWN_KEY, '1'); } catch(e) {}
      }, 2500);
    }
  }

  function closeAd() {
    overlay.classList.remove('show');
    document.body.classList.remove('no-scroll');
    // انیمیشن خروج
    setTimeout(function() {
      if (overlay && overlay.parentNode) overlay.parentNode.removeChild(overlay);
    }, 300);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', mount);
  } else {
    mount();
  }
})();
