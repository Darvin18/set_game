let gameId = null;
let boardCards = [];
let selectedIndices = [];
let locked = false;
let foundSets = 0;
let deckLeft = 0;
let lastSetTrio = null;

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
    deckLeft = state.deck_left;
    document.getElementById('deck-count').textContent = state.deck_left;
  }
  if (state.training) {
    const training = state.training;
    document.getElementById('training').classList.remove('hidden');
    document.getElementById('training-progress').textContent = `${training.best} из ${training.goal}`;
    document.getElementById('training-complete').classList.toggle('hidden', !training.completed);
  }
  if (state.sets_on_board !== undefined) {
    document.getElementById('sets-on-board').textContent = state.sets_on_board;
  }
  updateAdd3Button();
}

function updateAdd3Button() {
  const addAmount = Math.min(3, deckLeft);
  document.getElementById('btn-add3').disabled =
    addAmount === 0 || boardCards.length + addAmount > 21;
}

async function syncState(state) {
  if (!state) state = await api.getState(gameId);
  boardCards = state.board;
  renderBoard(boardCards);
  applyStats(state);
  return state;
}

function delay(ms) {
  return new Promise(resolve => setTimeout(resolve, ms));
}

async function startNewGame(restore = false) {
  if (locked) return;
  locked = true;
  try {
    const savedId = webGame && restore && sessionStorage.getItem(storageKey);
    const data = savedId ? await api.getState(savedId) : await api.newGame();
    gameId = data.game_id;
    if (webGame) sessionStorage.setItem(storageKey, gameId);
    selectedIndices = [];
    foundSets = data.found_sets || 0;
    document.getElementById('found-sets').textContent = foundSets;
    setMessage('');
    clearLastSet();
    const state = await syncState(webGame ? data : null);
    startTimer(state.elapsed_seconds);
    if (state.game_over) await endGame(state);
  } catch (error) {
    setMessage(error.message + ' Попробуйте начать новую игру.', 'err');
  } finally {
    locked = false;
  }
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
  try {
    await checkSelection();
  } catch (error) {
    setMessage(error.message, 'err');
    repaintCards();
  } finally {
    locked = false;
  }
}

async function checkSelection() {
  const els = selectedIndices.map(i => document.querySelector(`.card[data-index="${i}"]`));
  const trio = selectedIndices.map(i => boardCards[i]);
  const res = await api.checkSet(gameId, selectedIndices);
  els.forEach(el => el.classList.add(res.valid ? 'correct' : 'wrong'));
  setMessage(res.valid ? 'Это сет!' : 'Не сет', res.valid ? 'ok' : 'err');
  if (res.valid) {
    renderLastSet(trio);
    foundSets++;
    document.getElementById('found-sets').textContent = foundSets;
    await delay(650);
    const state = await syncState(webGame ? res : null);
    selectedIndices = [];
    if (state.game_over) await endGame(state);
  } else {
    applyStats(res);
    await delay(650);
    els.forEach(el => el.classList.remove('wrong', 'selected'));
    selectedIndices = [];
  }
}

async function addThree() {
  if (locked || !gameId) return;
  locked = true;
  try {
    const res = await api.add3(gameId);
    selectedIndices = [];
    const state = await syncState(webGame ? res : null);
    setMessage('');
    if (state.game_over) await endGame(state);
  } catch (error) {
    setMessage(error.message, 'err');
  } finally {
    locked = false;
  }
}

async function showHint() {
  if (locked || !gameId) return;
  let res;
  try {
    res = await api.hint(gameId);
  } catch (error) {
    setMessage(error.message, 'err');
    return;
  }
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

function renderLastSet(trio) {
  lastSetTrio = trio;
  document.querySelectorAll('.mini-card').forEach((slot, i) => {
    slot.innerHTML = '';
    if (!trio[i]) return;
    const card = renderCard(trio[i]);
    while (card.firstChild) slot.appendChild(card.firstChild);
  });
}

function clearLastSet() {
  lastSetTrio = null;
  document.querySelectorAll('.mini-card').forEach(slot => {
    slot.innerHTML = '';
  });
}

function repaintCards() {
  selectedIndices = [];
  renderBoard(boardCards);
  if (lastSetTrio) renderLastSet(lastSetTrio);
}

async function endGame(state) {
  stopTimer();
  const id = gameId;
  gameId = null;
  setMessage(`Партия окончена. Счёт: ${state.score}`, 'ok');
  if (state.published) {
    sessionStorage.removeItem(storageKey);
    return;
  }
  let entry;
  if (webGame && !state.guest) {
    if (!confirm('Сохранить результат в таблице рекордов?')) {
      sessionStorage.removeItem(storageKey);
      return;
    }
    entry = { game_id: id };
  } else {
    const name = prompt(`Игра окончена! Счёт: ${state.score}. Введите имя для таблицы рекордов:`);
    if (!name?.trim()) {
      if (webGame) sessionStorage.removeItem(storageKey);
      return;
    }
    entry = webGame ? { game_id: id, name } : { name, score: state.score, time: elapsedSeconds };
  }
  await api.postScore(entry);
  if (webGame) sessionStorage.removeItem(storageKey);
  await refreshLeaderboard();
}

function initBoardInteractions() {
  document.getElementById('board').addEventListener('click', e => {
    const card = e.target.closest('.card');
    if (card) toggleSelect(card);
  });
}
