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
document.querySelectorAll('[data-pack]').forEach(a => a.addEventListener('click', ev => {
  ev.preventDefault();
  document.getElementById('bk-type').value = a.dataset.pack;
  document.getElementById('bookform').scrollIntoView();
  document.getElementById('bk-name').focus({ preventScroll: true });
}));
document.querySelectorAll('form.join[data-to]').forEach(f => f.addEventListener('submit', ev => {
  ev.preventDefault();
  const [name, mail] = [...f.querySelectorAll('input')].map(i => i.value.trim());
  const done = f.querySelector('.done');
  done.innerHTML = 'Press send in your email app to join. <a href="gift.html">Get your wallpapers</a>';
  done.hidden = false;
  location.href = 'mailto:' + f.dataset.to + '?subject=' + encodeURIComponent('Fan list') + '&body=' + encodeURIComponent('Add me to the DJ Matari fan list.\n\nFirst name: ' + name + '\nEmail: ' + mail);
}));
