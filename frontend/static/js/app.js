/* ===== Toasts ===== */
document.querySelectorAll('.toast').forEach((el, i) => {
  setTimeout(() => el.classList.add('show'), 50 * i);
  setTimeout(() => el.classList.remove('show'), 3500 + 50 * i);
});

/* ===== Slider ===== */
(function () {
  const track = document.getElementById('sliderTrack');
  if (!track) return;

  const slides = Array.from(track.children);
  const total = slides.length;
  const prevBtn = document.getElementById('sliderPrev');
  const nextBtn = document.getElementById('sliderNext');
  const dotsWrap = document.getElementById('sliderDots');

  let index = 0;
  let timer = null;
  const AUTOPLAY_MS = 3000;

  slides.forEach((_, i) => {
    const dot = document.createElement('button');
    dot.type = 'button';
    dot.className = 'slider__dot' + (i === 0 ? ' is-active' : '');
    dot.setAttribute('aria-label', 'Слайд ' + (i + 1));
    dot.addEventListener('click', () => goTo(i));
    dotsWrap.appendChild(dot);
  });
  const dots = Array.from(dotsWrap.children);

  function goTo(i) {
    index = (i + total) % total;
    track.style.transform = 'translateX(' + (-index * 100) + '%)';
    dots.forEach((d, k) => d.classList.toggle('is-active', k === index));
  }

  function next() { goTo(index + 1); }
  function prev() { goTo(index - 1); }

  function startAutoplay() {
    stopAutoplay();
    timer = setInterval(next, AUTOPLAY_MS);
  }
  function stopAutoplay() {
    if (timer) { clearInterval(timer); timer = null; }
  }

  nextBtn.addEventListener('click', () => { next(); startAutoplay(); });
  prevBtn.addEventListener('click', () => { prev(); startAutoplay(); });

  const slider = track.closest('.slider');
  slider.addEventListener('mouseenter', stopAutoplay);
  slider.addEventListener('mouseleave', startAutoplay);
  slider.addEventListener('focusin', stopAutoplay);
  slider.addEventListener('focusout', startAutoplay);

  let touchX = null;
  slider.addEventListener('touchstart', e => { touchX = e.touches[0].clientX; }, { passive: true });
  slider.addEventListener('touchend', e => {
    if (touchX === null) return;
    const dx = e.changedTouches[0].clientX - touchX;
    if (Math.abs(dx) > 40) { dx < 0 ? next() : prev(); startAutoplay(); }
    touchX = null;
  });

  startAutoplay();
})();

/* ===== AJAX: проверка уникальности логина ===== */
(function () {
  const input = document.getElementById('loginInput');
  const hint = document.getElementById('loginHint');
  if (!input || !hint) return;

  let timer = null;

  function setHint(text, cls) {
    hint.textContent = text || '';
    hint.className = 'hint' + (cls ? ' ' + cls : '');
  }

  async function check(login) {
    if (!login) { setHint('', ''); return; }

    if (!/^[A-Za-z0-9_]{4,20}$/.test(login)) {
      setHint('Логин: 4–20 символов, латиница, цифры, _', 'bad');
      return;
    }

    try {
      const res = await fetch('/api/check-login?login=' + encodeURIComponent(login));
      const data = await res.json();
      if (!data.valid) {
        setHint('Логин: 4–20 символов, латиница, цифры, _', 'bad');
      } else if (data.available) {
        setHint('Логин свободен', 'ok');
      } else {
        setHint('Логин занят', 'bad');
      }
    } catch (e) {
      setHint('', '');
    }
  }

  input.addEventListener('input', () => {
    const login = input.value.trim();
    clearTimeout(timer);
    timer = setTimeout(() => check(login), 300);
  });
})();