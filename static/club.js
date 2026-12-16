// На страницах встреч используем фон, выбранный на игровой доске.
const background = localStorage.getItem('custom-bg');
if (background) {
  document.body.style.backgroundImage = `url("${background}")`;
  document.body.style.backgroundSize = 'cover';
  document.body.style.backgroundPosition = 'center';
  document.body.style.backgroundAttachment = 'fixed';
}

document.querySelectorAll('[data-post]').forEach(button => {
  button.onclick = async () => {
    button.disabled = true;
    try {
      const response = await fetch(button.dataset.post, {
        method: 'POST',
        headers: {'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value},
      });
      const data = await response.json();
      if (!response.ok) {
        alert(data.detail);
      } else if (data.favorited !== undefined && !button.closest('.favorites')) {
        button.setAttribute('aria-pressed', data.favorited);
        button.textContent = data.favorited ? '♥' : '♡';
      } else {
        location.reload();
      }
    } catch {
      alert('Обновите страницу и попробуйте ещё раз.');
    } finally {
      button.disabled = false;
    }
  };
});

const share = document.querySelector('#share');
if (share) {
  share.onclick = async () => {
    try {
      await navigator.clipboard.writeText(location.href);
      share.textContent = 'Ссылка скопирована';
    } catch {
      prompt('Скопируйте ссылку', location.href);
    }
  };
}
