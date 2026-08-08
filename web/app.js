const experiment = {
  accuracy: 0.8333333333333334,
  f1: 0.7126436781609196,
  auc: 0.8747159677752531,
  score: 0.7448511590310918,
  selected: [6, 8, 9, 11, 13, 15, 19, 20, 24, 27, 28, 30, 32, 34, 35, 36, 38],
  loss: [0.6846,0.6498,0.6221,0.6130,0.5962,0.5720,0.5255,0.4904,0.4883,0.4735,0.4646,0.4557,0.4509,0.4488,0.4521,0.4359,0.4419,0.4333,0.4411,0.4255,0.4594,0.4312,0.4401,0.4330,0.4244,0.4260,0.4272,0.4111,0.4303,0.4121,0.4283,0.4165,0.4075,0.4060,0.4077,0.4080,0.4143,0.4020,0.3988,0.4072,0.3966,0.3939,0.3977,0.3904,0.3894,0.4129,0.4036,0.3871,0.3810,0.3719]
};

const percent = (value) => `${(value * 100).toFixed(1)}%`;
document.querySelector('#accuracy').textContent = percent(experiment.accuracy);
document.querySelector('#f1').textContent = percent(experiment.f1);
document.querySelector('#auc').textContent = experiment.auc.toFixed(3);
document.querySelector('#features').textContent = `${experiment.selected.length} / 41`;
document.querySelector('#selection-score').textContent = `CV SCORE ${percent(experiment.score)}`;
document.querySelector('#last-epoch').textContent = `Epoch ${experiment.loss.length}`;
document.querySelector('#loss-change').textContent = `↓ ${percent(1 - experiment.loss.at(-1) / experiment.loss[0])}`;

const features = document.querySelector('#feature-grid');
for (let i = 0; i < 41; i += 1) {
  const item = document.createElement('span');
  item.className = `feature ${experiment.selected.includes(i) ? 'active' : ''}`;
  item.textContent = String(i + 1).padStart(2, '0');
  item.title = `Feature ${i + 1}${experiment.selected.includes(i) ? ' — selected' : ''}`;
  features.append(item);
}

function drawLossChart() {
  const canvas = document.querySelector('#loss-chart');
  const context = canvas.getContext('2d');
  const ratio = window.devicePixelRatio || 1;
  const { width, height } = canvas.getBoundingClientRect();
  canvas.width = width * ratio; canvas.height = height * ratio; context.scale(ratio, ratio);
  const pad = { top: 12, right: 8, bottom: 10, left: 8 };
  const min = Math.min(...experiment.loss) - 0.02, max = Math.max(...experiment.loss) + 0.02;
  const x = (i) => pad.left + i / (experiment.loss.length - 1) * (width - pad.left - pad.right);
  const y = (v) => pad.top + (max - v) / (max - min) * (height - pad.top - pad.bottom);
  context.strokeStyle = '#204b5b'; context.lineWidth = 1;
  for (let line = 1; line < 5; line += 1) { const lineY = pad.top + line * (height - pad.top - pad.bottom) / 5; context.beginPath(); context.moveTo(pad.left, lineY); context.lineTo(width - pad.right, lineY); context.stroke(); }
  const gradient = context.createLinearGradient(0, 0, 0, height); gradient.addColorStop(0, 'rgba(34,211,167,.33)'); gradient.addColorStop(1, 'rgba(34,211,167,0)');
  context.beginPath(); experiment.loss.forEach((value, index) => index ? context.lineTo(x(index), y(value)) : context.moveTo(x(index), y(value))); context.lineTo(x(experiment.loss.length - 1), height); context.lineTo(x(0), height); context.closePath(); context.fillStyle = gradient; context.fill();
  context.beginPath(); experiment.loss.forEach((value, index) => index ? context.lineTo(x(index), y(value)) : context.moveTo(x(index), y(value))); context.strokeStyle = '#22d3a7'; context.lineWidth = 2.5; context.stroke();
  context.fillStyle = '#22d3a7'; context.beginPath(); context.arc(x(experiment.loss.length - 1), y(experiment.loss.at(-1)), 4, 0, Math.PI * 2); context.fill();
}
drawLossChart(); window.addEventListener('resize', drawLossChart);

const dialog = document.querySelector('#image-dialog');
const dialogImage = document.querySelector('#dialog-image');
document.querySelectorAll('.image-button').forEach((button) => button.addEventListener('click', () => {
  dialogImage.src = button.dataset.image;
  dialog.showModal();
}));
document.querySelector('#close-dialog').addEventListener('click', () => dialog.close());
dialog.addEventListener('click', (event) => { if (event.target === dialog) dialog.close(); });
