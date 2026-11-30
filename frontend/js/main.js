document.addEventListener('DOMContentLoaded', () => {
  renderBoard(MOCK_BOARD);

  const open = id => document.getElementById(id).classList.remove('hidden');

  document.getElementById('nav-rules').addEventListener('click', e => {
    e.preventDefault();
    open('modal-rules');
  });

  document.getElementById('nav-leaderboard').addEventListener('click', e => {
    e.preventDefault();
    open('modal-leaderboard');
  });

  document.getElementById('nav-new-game').addEventListener('click', e => {
    e.preventDefault();
  });

  document.querySelectorAll('.win-close').forEach(btn => {
    btn.addEventListener('click', () => btn.closest('.win-window').classList.add('hidden'));
  });
});
