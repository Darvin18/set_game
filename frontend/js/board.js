let gameId = null;
let boardCards = [];
let selectedIndices = [];
let locked = false;
let foundSets = 0;

function renderBoard(cards) {
  const board = document.getElementById('board');
  board.innerHTML = '';
  board.style.setProperty('--cols', Math.ceil(cards.length / 3));
  cards.forEach((card, i) => {
    const el = renderCard(card);
    el.dataset.index = i;
    board.appendChild(el);
  });
}

function setMessage(text, cls = '') {
  const msg = document.getElementById('message');
  msg.textContent = text;
  msg.className = `message ${cls}`;
}

function applyStats(state) {
  if (state.score !== undefined) {
    document.getElementById('score').textContent = state.score;
  }
  if (state.deck_left !== undefined) {
    document.getElementById('deck-count').textContent = state.deck_left;
  }
  if (state.sets_on_board !== undefined) {
    document.getElementById('sets-on-board').textContent = state.sets_on_board;
  }
}

async function syncState() {
  const state = await api.getState(gameId);
  boardCards = state.board;
  renderBoard(boardCards);
  applyStats(state);
  return state;
}

function delay(ms) {
  return new Promise(resolve => setTimeout(resolve, ms));
}

async function startNewGame() {
  const data = await api.newGame();
  gameId = data.game_id;
  boardCards = data.board;
  selectedIndices = [];
  foundSets = 0;
  locked = false;
  renderBoard(boardCards);
  applyStats(data);
  document.getElementById('found-sets').textContent = '0';
  setMessage('');
}

function toggleSelect(el) {
  if (locked || !gameId) return;
  const idx = Number(el.dataset.index);
  if (el.classList.contains('selected')) {
    el.classList.remove('selected');
    selectedIndices = selectedIndices.filter(i => i !== idx);
    return;
  }
  if (selectedIndices.length >= 3) return;
  el.classList.add('selected');
  selectedIndices.push(idx);
  if (selectedIndices.length === 3) evaluateSelection();
}

async function evaluateSelection() {
  locked = true;
  const els = selectedIndices.map(i => document.querySelector(`.card[data-index="${i}"]`));
  const res = await api.checkSet(gameId, selectedIndices);
  els.forEach(el => el.classList.add(res.valid ? 'correct' : 'wrong'));
  setMessage(res.valid ? 'Это сет!' : 'Не сет', res.valid ? 'ok' : 'err');
  if (res.valid) {
    foundSets++;
    document.getElementById('found-sets').textContent = foundSets;
    await delay(650);
    const state = await syncState();
    selectedIndices = [];
    locked = false;
    if (state.game_over) endGame(state.score);
  } else {
    applyStats(res);
    await delay(650);
    els.forEach(el => el.classList.remove('wrong', 'selected'));
    selectedIndices = [];
    locked = false;
  }
}

async function addThree() {
  if (locked || !gameId) return;
  try {
    await api.add3(gameId);
    selectedIndices = [];
    await syncState();
    setMessage('');
  } catch {
    setMessage('Нельзя добавить карты', 'err');
  }
}

async function showHint() {
  if (locked || !gameId) return;
  const res = await api.hint(gameId);
  if (!res.indices) {
    setMessage('Сетов на поле нет — жми «Ещё 3 карты»');
    return;
  }
  res.indices.forEach(i => {
    document.querySelector(`.card[data-index="${i}"]`)?.classList.add('hint');
  });
  setTimeout(() => {
    document.querySelectorAll('.card.hint').forEach(el => el.classList.remove('hint'));
  }, 2000);
}

function endGame(score) {
  stopTimer();
  const name = prompt(`Игра окончена! Счёт: ${score}. Введите имя для таблицы рекордов:`);
  if (name) {
    api.postScore({ name, score, time: elapsedSeconds }).then(refreshLeaderboard);
  }
}

function initBoardInteractions() {
  document.getElementById('board').addEventListener('click', e => {
    const card = e.target.closest('.card');
    if (card) toggleSelect(card);
  });
}
