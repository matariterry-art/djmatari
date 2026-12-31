{
  const f = document.getElementById('bookform');
  if (f) f.addEventListener('submit', ev => {
    ev.preventDefault();
    const v = id => document.getElementById(id).value.trim();
    const body = [['Booking', 'bk-type'], ['Name', 'bk-name'], ['Email', 'bk-mail'], ['Date', 'bk-date'], ['City and venue', 'bk-city'], ['Budget', 'bk-budget'], ['Details', 'bk-note']]
      .map(([l, id]) => l + ': ' + v(id)).join('\n');
    document.getElementById('bk-done').textContent = 'Your email app should open with the request ready to send. If it does not, write to ' + f.dataset.to + '.';
    location.href = 'mailto:' + f.dataset.to + '?subject=' + encodeURIComponent('Booking request: ' + v('bk-type')) + '&body=' + encodeURIComponent(body);
  });
}
