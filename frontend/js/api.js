async function apiFetch(path, options = {}) {
  const res = await fetch(`/api${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) throw new Error(`API ${path}: ${res.status}`);
  return res.json();
}

const api = {
  newGame: () => apiFetch('/game/new', { method: 'POST' }),
  getState: id => apiFetch(`/game/${id}`),
  checkSet: (id, indices) =>
    apiFetch(`/game/${id}/check`, { method: 'POST', body: JSON.stringify({ indices }) }),
  hint: id => apiFetch(`/game/${id}/hint`, { method: 'POST' }),
  add3: id => apiFetch(`/game/${id}/add3`, { method: 'POST' }),
  getLeaderboard: () => apiFetch('/leaderboard'),
  postScore: entry =>
    apiFetch('/leaderboard', { method: 'POST', body: JSON.stringify(entry) }),
};
