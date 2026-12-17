const form = document.querySelector('#booking'), done = document.querySelector('#done'), summary = document.querySelector('#summary');
const el = id => document.getElementById(id);
const chosen = () => el('service').selectedOptions[0];
function isoDay(offset) {
  const d = new Date(); d.setDate(d.getDate() + offset);
  return new Date(d - d.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
}
const rules = {
  service: v => v ? '' : 'Choose a service from the list.',
  date: v => !v ? 'Enter a full date.' : v < isoDay(1) ? 'Choose a date from tomorrow onwards.' : '',
  time: v => {
    if (!v) return 'Choose a time.';
    const slot = el('service').value && chosen().dataset.slot;
    return slot && v !== slot ? `This service is only available at ${slot}. Choose ${slot}.` : '';
  },
  name: v => /^[\p{L}\p{M} .'-]{2,50}$/u.test(v) ? '' : 'Enter a name of 2 to 50 letters. Spaces, dots, hyphens and apostrophes are allowed.',
  problem: v => v.length >= 10 && v.length <= 200 ? '' : 'Describe the problem in 10 to 200 characters.'
};
el('date').min = isoDay(1);
const wanted = new URLSearchParams(location.search).get('service');
if ([...el('service').options].some(o => o.value === wanted)) el('service').value = wanted;
form.addEventListener('submit', e => {
  e.preventDefault();
  done.textContent = ''; summary.textContent = '';
  const bad = [];
  for (const [id, rule] of Object.entries(rules)) {
    const message = rule(el(id).value.trim());
    el(id + '-error').textContent = message;
    el(id).setAttribute('aria-invalid', Boolean(message));
    if (message) bad.push(id);
  }
  if (bad.length) {
    summary.textContent = `Fix ${bad.length} ${bad.length === 1 ? 'field' : 'fields'} to continue.`;
    el(bad[0]).focus();
  } else {
    done.textContent = `Details accepted: ${chosen().textContent} on ${el('date').value} at ${el('time').value}. This is a demo, so nothing was sent or saved.`;
  }
});
