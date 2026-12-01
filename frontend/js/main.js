document.addEventListener('DOMContentLoaded', () => {
  renderBoard(boardCards);
  updateStats();
  initBoardInteractions();

  const open = id => document.getElementById(id).classList.remove('hidden');

  document.getElementById('nav-rules').addEventListener('click', e => {
    e.preventDefault();
    open('modal-rules');
  });

  document.getElementById('nav-leaderboard').addEventListener('click', e => {
    e.preventDefault();
    open('modal-leaderboard');
  });

  const startNewGame = e => {
    if (e) e.preventDefault();
    newGame();
  };

  document.getElementById('nav-new-game').addEventListener('click', startNewGame);
  document.getElementById('btn-new-game').addEventListener('click', startNewGame);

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
