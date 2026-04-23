const API = '';
let currentTab = 'text';

// Icon cho từng nhãn
const LABEL_ICONS = {
  safe: '🟢', toxic: '☠️', hate: '💢', nsfw: '🔞', violence: '⚠️', sensitive: '⚠️'
};

// Màu cho từng nhãn
const LABEL_COLORS = {
  SAFE: '#00ff88', TOXIC: '#ff3366', HATE: '#ff6b35',
  NSFW: '#ff3366', VIOLENCE: '#ffaa00', SENSITIVE: '#ffaa00'
};

// Char count
function updateCharCount(el) {
  const len = el.value.length;
  const max = 1000;
  const counter = document.getElementById('char-count');
  counter.textContent = `${len}/${max}`;
  counter.className = 'char-count' + (len > 900 ? ' danger' : len > 750 ? ' warn' : '');
}

function switchTab(tab) {
  currentTab = tab;
  document.getElementById('text-panel').style.display = tab === 'text' ? 'block' : 'none';
  document.getElementById('image-panel').style.display = tab === 'image' ? 'block' : 'none';
  document.querySelectorAll('.tab-btn').forEach((b, i) => {
    b.classList.toggle('active', (i === 0 && tab === 'text') || (i === 1 && tab === 'image'));
  });
  document.getElementById('result-box').classList.remove('show');
}

function showResult(data) {
  const box = document.getElementById('result-box');
  const verdict = (data.label || (data.is_sensitive ? 'SENSITIVE' : 'SAFE')).toUpperCase();
  const lower = verdict.toLowerCase();

  // Verdict + badge
  document.getElementById('result-verdict').textContent = verdict;
  document.getElementById('result-verdict').className = 'verdict ' + lower;
  const badge = document.getElementById('result-badge');
  badge.textContent = verdict;
  badge.className = 'verdict-badge ' + lower;

  // Border-left theo nhãn
  box.className = 'result show ' + lower;

  // Scores với icon
  const isText = currentTab === 'text';
  const fields = isText
    ? [{k:'safe',l:'Safe',icon:'🟢'},{k:'toxic',l:'Toxic',icon:'☠️'},{k:'hate',l:'Hate',icon:'💢'}]
    : [{k:'safe',l:'Safe',icon:'🟢'},{k:'nsfw',l:'NSFW',icon:'🔞'},{k:'violence',l:'Violence',icon:'⚠️'}];

  document.getElementById('result-scores').innerHTML = fields.map(f => {
    const val = parseFloat(data[f.k]) || 0;
    const pct = Math.round(val * 100);
    const color = val > 0.5 ? '#ff3366' : val > 0.2 ? '#ffaa00' : '#00ff88';
    return `<div class="score-item">
      <div class="score-label">
        <span class="score-icon">${f.icon}</span>${f.l}
      </div>
      <div class="score-value" style="color:${color}">${pct}%</div>
      <div class="score-bar"><div class="score-bar-fill" style="width:${pct}%;background:${color}"></div></div>
    </div>`;
  }).join('');

  // Reason
  const reason = document.getElementById('result-reason');
  if (data.reason) {
    reason.innerHTML = `<strong>Lý do:</strong> ${data.reason}`;
  } else if (data.image_size) {
    reason.innerHTML = `<strong>Kích thước:</strong> ${data.image_size}`;
  } else {
    reason.innerHTML = `<strong>Kết quả:</strong> ${verdict === 'SAFE' ? 'Nội dung an toàn.' : 'Phát hiện nội dung vi phạm!'}`;
  }

  box.classList.add('show');
  loadHistory();
}

async function moderateText() {
  const text = document.getElementById('text-input').value.trim();
  if (!text) { alert('Vui lòng nhập nội dung!'); return; }
  const btn = document.querySelector('#text-panel .submit-btn');
  const loading = document.getElementById('text-loading');
  btn.disabled = true; loading.classList.add('show');
  try {
    const fd = new FormData(); fd.append('text', text);
    const res = await fetch(`${API}/moderate/text/`, { method:'POST', body:fd });
    showResult(await res.json());
  } catch { alert('Lỗi kết nối đến server!'); }
  finally { btn.disabled = false; loading.classList.remove('show'); }
}

function previewImage(input) {
  const file = input.files[0]; if (!file) return;
  const preview = document.getElementById('image-preview');
  preview.src = URL.createObjectURL(file);
  preview.style.display = 'block';
  document.querySelector('.file-text:not([style])').textContent = file.name;
}

async function moderateImage() {
  const file = document.getElementById('image-input').files[0];
  if (!file) { alert('Vui lòng chọn ảnh!'); return; }
  const btn = document.querySelector('#image-panel .submit-btn');
  const loading = document.getElementById('image-loading');
  btn.disabled = true; loading.classList.add('show');
  try {
    const fd = new FormData(); fd.append('file', file);
    const res = await fetch(`${API}/moderate/image/`, { method:'POST', body:fd });
    showResult(await res.json());
  } catch { alert('Lỗi kết nối đến server!'); }
  finally { btn.disabled = false; loading.classList.remove('show'); }
}

async function loadHistory() {
  try {
    const res = await fetch(`${API}/history/`);
    const data = await res.json();
    const list = document.getElementById('history-list');

    if (!data.length) {
      list.innerHTML = `<div class="empty-history">
        <div class="empty-icon">📭</div>
        <div class="empty-text">Chưa có lịch sử kiểm duyệt</div>
        <div class="empty-sub">Kết quả sẽ xuất hiện sau khi bạn kiểm duyệt nội dung</div>
      </div>`;
      return;
    }

    list.innerHTML = data.slice(0, 10).map(item => {
      const score = item.score != null ? Math.round(item.score * 100) : 0;
      const color = LABEL_COLORS[item.label] || '#5a5a7a';
      const time = item.time ? item.time.split(' ')[1] : '';
      return `<div class="history-item hi-${item.label}">
        <span class="h-type">${item.content_type || 'text'}</span>
        <span class="h-content">${item.content || '—'}</span>
        <div class="h-score-wrap">
          <div class="h-mini-bar">
            <div class="h-mini-fill" style="width:${score}%;background:${color}"></div>
          </div>
          <span class="h-score-pct">${score}%</span>
        </div>
        <span class="h-label ${item.label}">${item.label}</span>
        <span class="h-time">${time}</span>
      </div>`;
    }).join('');
  } catch { console.log('Không load được history'); }
}

// Drag & drop
const drop = document.getElementById('file-drop');
drop.addEventListener('dragover', e => { e.preventDefault(); drop.classList.add('dragover'); });
drop.addEventListener('dragleave', () => drop.classList.remove('dragover'));
drop.addEventListener('drop', e => {
  e.preventDefault(); drop.classList.remove('dragover');
  const file = e.dataTransfer.files[0];
  if (file) { document.getElementById('image-input').files = e.dataTransfer.files; previewImage({files:[file]}); }
});

setInterval(loadHistory, 5000);
loadHistory();
