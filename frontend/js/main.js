let elapsedSeconds = 0;
let timerId = null;

function startTimer() {
  stopTimer();
  elapsedSeconds = 0;
  document.getElementById('timer').textContent = '0';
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
  startNewGame();
  startTimer();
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
    startTimer();
  };

  document.getElementById('nav-new-game').addEventListener('click', restart);
  document.getElementById('btn-new-game').addEventListener('click', restart);
  document.getElementById('btn-add3').addEventListener('click', addThree);
  document.getElementById('btn-hint').addEventListener('click', showHint);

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
