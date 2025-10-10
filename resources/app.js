document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('upload-form');
  const textarea = document.getElementById('json-input');
  const result = document.getElementById('upload-result');
  const spinner = document.getElementById('spinner');

  function setLoading(on) {
    if (!spinner) return;
    spinner.style.display = on ? 'inline-block' : 'none';
  }

  form?.addEventListener('submit', async (e) => {
    e.preventDefault();
    result.textContent = '';
    let payloadText = textarea.value.trim();
    if (!payloadText) {
      result.textContent = 'Please enter JSON.';
      return;
    }
    // Validate JSON before sending
    try {
      JSON.parse(payloadText);
    } catch (err) {
      result.textContent = 'Invalid JSON: ' + err;
      return;
    }
    setLoading(true);
    try {
      const resp = await fetch('/upload', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: payloadText
      });
      const text = await resp.text();
      try {
        const json = JSON.parse(text);
        result.textContent = JSON.stringify(json, null, 2);
      } catch {
        result.textContent = text;
      }
    } catch (err) {
      result.textContent = 'Request failed: ' + err;
    } finally {
      setLoading(false);
    }
  });
});
