const webGame = location.pathname === '/play/';
const meetingId = new URLSearchParams(location.search).get('project_id');
const storageKey = 'set-game-' + (meetingId ?? 'quick');

async function apiFetch(path, options = {}) {
  const headers = { 'Content-Type': 'application/json' };
  if (webGame) {
    const cookie = document.cookie.split('; ').find(item => item.startsWith('csrftoken='));
    if (cookie) headers['X-CSRFToken'] = cookie.split('=')[1];
  }
  const res = await fetch(`/api${path}`, {
    headers,
    ...options,
  });
  if (!res.ok) {
    const error = await res.json().catch(() => ({}));
    throw new Error(error.detail || 'Ошибка запроса. Обновите страницу.');
  }
  return res.json();
}

const api = {
  newGame: () => apiFetch('/game/new', {
    method: 'POST',
    body: webGame && meetingId !== null ? JSON.stringify({ project_id: Number(meetingId) }) : undefined,
  }),
  getState: id => apiFetch(`/game/${id}`),
  checkSet: (id, indices) =>
    apiFetch(`/game/${id}/check`, { method: 'POST', body: JSON.stringify({ indices }) }),
  hint: id => apiFetch(`/game/${id}/hint`, { method: 'POST' }),
  add3: id => apiFetch(`/game/${id}/add3`, { method: 'POST' }),
  getLeaderboard: () => apiFetch('/leaderboard'),
  postScore: entry =>
    apiFetch('/leaderboard', { method: 'POST', body: JSON.stringify(entry) }),
};
