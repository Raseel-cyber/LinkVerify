const form = document.getElementById('scan-form');
const button = document.getElementById('scan-button');
const result = document.getElementById('result');
const statusText = document.getElementById('result-status');
const message = document.getElementById('result-message');
const details = document.getElementById('result-details');
const advisory = document.getElementById('google-advisory');

form.addEventListener('submit', async event => {
  event.preventDefault();
  result.hidden = true;
  advisory.hidden = true;
  details.replaceChildren();
  button.disabled = true;
  button.textContent = 'Analyzing…';
  try {
    const response = await fetch('/api/check-url', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        url: document.getElementById('url-input').value.trim(),
        consent: document.getElementById('consent').checked
      })
    });
    if (!response.ok) throw new Error('Request failed');
    const data = await response.json();
    result.className = 'result ' + (['clear','suspicious','threat','unknown'].includes(data.status) ? data.status : 'unknown');
    statusText.textContent = data.title;
    message.textContent = data.message;
    for (const indicator of data.indicators || []) {
      const item = document.createElement('li');
      item.textContent = indicator;
      details.appendChild(item);
    }
    advisory.hidden = !data.google_warning;
  } catch {
    result.className = 'result unknown';
    statusText.textContent = 'Unable to verify';
    message.textContent = 'The request failed. This link has not been verified.';
  } finally {
    result.hidden = false;
    button.disabled = false;
    button.textContent = 'Check URL →';
  }
});
