// Walk the four operations in order. Each thread stores its own snapshot.
const modes = document.querySelector('#modes');
const buttons = modes.querySelectorAll('button');
const events = document.querySelectorAll('.events g');
const counts = document.querySelectorAll('.counts text');

function showSchedule(order, selected) {
  let counter = 0;
  const snapshots = {};
  const descriptions = [];
  [...order].forEach((thread, i) => {
    const write = thread in snapshots;
    if (write) counter = snapshots[thread] + 1;
    else snapshots[thread] = counter;
    const action = write ? 'write' : 'read';
    events[i].setAttribute('transform', 'translate(' + (116 + 84*i) + ' ' + (thread === 'A' ? 68 : 116) + ')');
    events[i].querySelector('text').textContent = action + ' ' + counter;
    counts[i].textContent = counter;
    descriptions.push(thread + ' ' + action + 's ' + counter);
  });
  document.querySelector('#sequence').textContent = descriptions.join(', ') + '.';
  document.querySelector('#outcome').textContent = counter === 2
    ? 'Expected 2, got 2. Thread B saw the first update.'
    : 'Expected 2, got 1. Both threads read the same value.';
  buttons.forEach(button => button.setAttribute('aria-pressed', button === selected));
}

buttons[0].onclick = () => showSchedule('AABB', buttons[0]);
buttons[1].onclick = () => showSchedule('ABAB', buttons[1]);
modes.hidden = false;
