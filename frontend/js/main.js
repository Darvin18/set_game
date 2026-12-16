let elapsedSeconds = 0;
let timerId = null;

function startTimer(seconds = 0) {
  stopTimer();
  elapsedSeconds = seconds;
  document.getElementById('timer').textContent = seconds;
  timerId = setInterval(() => {
    elapsedSeconds++;
    document.getElementById('timer').textContent = elapsedSeconds;
  }, 1000);
}

function stopTimer() {
  clearInterval(timerId);
  timerId = null;
}

async function refreshLeaderboard() {
  const data = await api.getLeaderboard();
  const list = document.getElementById('leaderboard-list');
  list.innerHTML = '';
  data.entries.forEach(e => {
    const li = document.createElement('li');
    li.textContent = `${e.name} — ${e.score} (${e.time} сек)`;
    list.appendChild(li);
  });
}

document.addEventListener('DOMContentLoaded', () => {
  if (webGame) {
    const back = document.getElementById('back-meetings');
    back.hidden = false;
    if (meetingId) back.href = '/projects/' + encodeURIComponent(meetingId) + '/';
  }
  startNewGame(true);
  initBoardInteractions();

  const open = id => document.getElementById(id).classList.remove('hidden');

  document.getElementById('nav-rules').addEventListener('click', e => {
    e.preventDefault();
    open('modal-rules');
  });

  document.getElementById('nav-leaderboard').addEventListener('click', e => {
    e.preventDefault();
    refreshLeaderboard();
    open('modal-leaderboard');
  });

  const restart = e => {
    if (e) e.preventDefault();
    startNewGame();
  };

  document.getElementById('btn-customize').addEventListener('click', () => {
    open('modal-customize');
  });

  CARD_COLORS.forEach((color, i) => {
    const input = document.getElementById(`card-color-${i}`);
    input.value = color;
    input.addEventListener('input', () => {
      setCardColor(i, input.value);
      repaintCards();
    });
  });

  const BG_KEY = 'custom-bg';

  const applyBackground = dataUrl => {
    document.body.style.backgroundImage = `url("${dataUrl}")`;
    document.body.style.backgroundSize = 'cover';
    document.body.style.backgroundPosition = 'center';
    document.body.style.backgroundAttachment = 'fixed';
  };

  const clearBackground = () => {
    ['backgroundImage', 'backgroundSize', 'backgroundPosition', 'backgroundAttachment']
      .forEach(p => document.body.style.removeProperty(p.replace(/[A-Z]/g, c => '-' + c.toLowerCase())));
  };

  const savedBg = localStorage.getItem(BG_KEY);
  if (savedBg) applyBackground(savedBg);

  document.getElementById('bg-upload').addEventListener('change', e => {
    const file = e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      applyBackground(reader.result);
      try {
        localStorage.setItem(BG_KEY, reader.result);
      } catch {
        setMessage('Фон применён, но файл слишком большой для сохранения', 'err');
      }
    };
    reader.readAsDataURL(file);
  });

  document.getElementById('btn-clear-bg').addEventListener('click', () => {
    clearBackground();
    localStorage.removeItem(BG_KEY);
    document.getElementById('bg-upload').value = '';
  });

  document.getElementById('btn-reset-colors').addEventListener('click', () => {
    resetCardColors();
    CARD_COLORS.forEach((c, i) => {
      document.getElementById(`card-color-${i}`).value = c;
    });
    repaintCards();
  });

  document.getElementById('nav-new-game').addEventListener('click', restart);
  document.getElementById('btn-new-game').addEventListener('click', restart);
  document.getElementById('btn-add3').addEventListener('click', addThree);
  document.getElementById('btn-hint').addEventListener('click', showHint);

  let logoClicks = 0;
  document.querySelector('.logo-img').addEventListener('click', () => {
    if (++logoClicks === 10) {
      open('modal-easter');
      logoClicks = 0;
    }
  });

  document.querySelectorAll('.win-close').forEach(btn => {
    btn.addEventListener('click', () => btn.closest('.win-window').classList.add('hidden'));
  });

  initWindowDrag();
});

let topZ = 100;

function initWindowDrag() {
  document.querySelectorAll('.win-window').forEach(win => {
    win.addEventListener('mousedown', () => {
      win.style.zIndex = ++topZ;
    });
    win.querySelector('.win-titlebar').addEventListener('mousedown', e => {
      if (e.button !== 0 || e.target.closest('.win-close')) return;
      e.preventDefault();
      const rect = win.getBoundingClientRect();
      win.style.left = rect.left + 'px';
      win.style.top = rect.top + 'px';
      win.style.transform = 'none';
      const dx = e.clientX - rect.left;
      const dy = e.clientY - rect.top;
      const move = ev => {
        const x = Math.min(Math.max(ev.clientX - dx, 0), window.innerWidth - rect.width);
        const y = Math.min(Math.max(ev.clientY - dy, 0), window.innerHeight - rect.height);
        win.style.left = x + 'px';
        win.style.top = y + 'px';
      };
      const up = () => {
        document.removeEventListener('mousemove', move);
        document.removeEventListener('mouseup', up);
      };
      document.addEventListener('mousemove', move);
      document.addEventListener('mouseup', up);
    });
  });
}
