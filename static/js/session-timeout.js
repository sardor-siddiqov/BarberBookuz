(() => {
  const script = document.currentScript;
  const csrfInput = document.querySelector('#session-activity-token input[name="csrfmiddlewaretoken"]');

  if (!script || !csrfInput) {
    console.error('Session timeout configuration is missing.');
    return;
  }

  const timeoutMs = Number(script.dataset.timeoutMs);
  const activityUrl = script.dataset.activityUrl;
  const loginUrl = script.dataset.loginUrl;
  const activityPingIntervalMs = 60_000;
  let timeoutId;
  let lastPingAt = 0;

  const redirectToLogin = () => window.location.replace(loginUrl);
  const scheduleLogout = () => {
    window.clearTimeout(timeoutId);
    timeoutId = window.setTimeout(redirectToLogin, timeoutMs);
  };

  const recordActivity = () => {
    scheduleLogout();
    const now = Date.now();
    if (now - lastPingAt < activityPingIntervalMs) {
      return;
    }

    lastPingAt = now;
    fetch(activityUrl, {
      method: 'POST',
      credentials: 'same-origin',
      keepalive: true,
      headers: {
        'X-CSRFToken': csrfInput.value,
        'X-Requested-With': 'XMLHttpRequest',
      },
    }).then((response) => {
      if (response.redirected || response.status === 401) {
        redirectToLogin();
      } else if (!response.ok) {
        console.error('Could not refresh the active session.', response.status);
      }
    }).catch((error) => {
      console.error('Could not refresh the active session.', error);
    });
  };

  ['pointerdown', 'keydown', 'input', 'change', 'scroll', 'touchstart'].forEach((eventName) => {
    document.addEventListener(eventName, recordActivity, { passive: true });
  });

  scheduleLogout();
})();
