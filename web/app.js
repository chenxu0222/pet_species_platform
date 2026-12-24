// 猫狗识别 · 宠物店平台 网页端
const BASE = ''; // 同源（通过后端 /web 访问）

let token = localStorage.getItem('token') || '';
let currentMode = { species: 'name', store: 'nearby' };

// ---------- 基础请求 ----------
async function api(path, opts = {}) {
  const headers = Object.assign({}, opts.headers || {});
  if (opts.body && !(opts.body instanceof FormData) && !headers['Content-Type']) {
    headers['Content-Type'] = 'application/json';
  }
  if (token) headers.Authorization = 'Bearer ' + token;
  const resp = await fetch(BASE + path, Object.assign({}, opts, { headers }));
  if (resp.status === 401) {
    token = '';
    localStorage.removeItem('token');
    updateMine();
    throw new Error('未登录或登录已过期');
  }
  const data = await resp.json().catch(() => ({}));
  if (!resp.ok) throw new Error(data.detail || ('请求失败 ' + resp.status));
  return data;
}

async function login(username) {
  const data = await api('/api/v1/auth/login', {
    method: 'POST',
    body: JSON.stringify({ code: username, nickname: username }),
  });
  token = data.token;
  localStorage.setItem('token', token);
  return data;
}

// ---------- 页面切换 ----------
document.querySelectorAll('.tab').forEach((btn) => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.tab').forEach((b) => b.classList.remove('active'));
    btn.classList.add('active');
    const page = btn.dataset.page;
    document.querySelectorAll('.page').forEach((p) => p.classList.remove('active'));
    document.getElementById('page-' + page).classList.add('active');
    if (page === 'mine') updateMine();
    if (page === 'store') loadStores();
  });
});

// ============ 识别 ============
const fileInput = document.getElementById('fileInput');
const preview = document.getElementById('preview');
let selectedFile = null;

fileInput.addEventListener('change', () => {
  selectedFile = fileInput.files[0] || null;
  if (selectedFile) {
    preview.src = URL.createObjectURL(selectedFile);
    preview.classList.remove('hidden');
    document.getElementById('recogResult').classList.add('hidden');
    document.getElementById('recogText').textContent = '';
    document.getElementById('recogSpecies').textContent = '';
  }
});

document.getElementById('btnRecognize').addEventListener('click', async () => {
  if (!selectedFile) { alert('请先选择图片'); return; }
  if (!token) { alert('请先到「我的」登录'); return; }
  const btn = document.getElementById('btnRecognize');
  btn.disabled = true;
  btn.textContent = '识别中...';
  document.getElementById('recogResult').classList.remove('hidden');
  const speciesEl = document.getElementById('recogSpecies');
  const textEl = document.getElementById('recogText');
  speciesEl.textContent = '';
  textEl.textContent = '';

  try {
    const up = await uploadFile(selectedFile);
    await recognizeSSE(up.image_id, (evt) => {
      if (evt.type === 'recognition') {
        speciesEl.textContent = '识别物种：' + evt.species +
          (evt.confidence ? `（置信度 ${evt.confidence}）` : '');
      } else if (evt.type === 'text') {
        textEl.textContent += evt.delta;
      } else if (evt.type === 'error') {
        textEl.textContent = '错误：' + evt.message;
      }
    });
  } catch (e) {
    textEl.textContent = '识别失败：' + e.message;
  } finally {
    btn.disabled = false;
    btn.textContent = '开始识别';
  }
});

async function uploadFile(file) {
  const fd = new FormData();
  fd.append('file', file);
  return await api('/api/v1/upload', { method: 'POST', body: fd });
}

async function recognizeSSE(imageId, onEvent) {
  const resp = await fetch(BASE + '/api/v1/recognize', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': 'Bearer ' + token,
    },
    body: JSON.stringify({ image_id: imageId }),
  });
  const reader = resp.body.getReader();
  const decoder = new TextDecoder();
  let buf = '';
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buf += decoder.decode(value, { stream: true });
    let idx;
    while ((idx = buf.indexOf('\n\n')) !== -1) {
      const block = buf.slice(0, idx);
      buf = buf.slice(idx + 2);
      const line = block.split('\n').find((l) => l.startsWith('data:'));
      if (!line) continue;
      const payload = line.slice(5).trim();
      if (!payload) continue;
      onEvent(JSON.parse(payload));
    }
  }
}

// ============ 查询 ============
document.querySelectorAll('#page-species .seg-btn').forEach((btn) => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('#page-species .seg-btn').forEach((b) => b.classList.remove('active'));
    btn.classList.add('active');
    currentMode.species = btn.dataset.mode;
    document.getElementById('speciesInput').placeholder =
      currentMode.species === 'name' ? '输入物种名（如英短、柯基）' : '描述外貌（如黄白色短毛竖耳圆脸小型犬）';
  });
});

document.getElementById('btnSearch').addEventListener('click', async () => {
  const kw = document.getElementById('speciesInput').value.trim();
  if (!kw) { alert('请输入内容'); return; }
  const box = document.getElementById('speciesResult');
  box.innerHTML = '<div class="empty">查询中...</div>';
  try {
    if (currentMode.species === 'name') {
      const r = await api('/api/v1/species/' + encodeURIComponent(kw));
      box.innerHTML = renderSpeciesDetail(r);
    } else {
      const r = await api('/api/v1/species/describe', { method: 'POST', body: JSON.stringify({ description: kw }) });
      box.innerHTML = renderCandidates(r);
    }
  } catch (e) {
    box.innerHTML = '<div class="empty">未找到或查询失败</div>';
  }
});

function renderSpeciesDetail(r) {
  const img = r.image_url ? `<img class="preview" src="${r.image_url}" alt="">` : '';
  const fav = token ? `<button class="fav-btn" data-fav-type="1" data-fav-id="${r.id}">收藏</button>` : '';
  return `<div class="card">
    <h3>${r.species_name}</h3>${img}
    <div class="field"><span class="label">外貌特点</span>${r.appearance_desc}</div>
    <div class="field"><span class="label">性格特点</span>${r.characteristics}</div>
    <div class="field"><span class="label">生活习性</span>${r.habits}</div>
    <div class="field"><span class="label">适合人群</span>${r.suitable_owner}</div>
    ${r.care_tips ? `<div class="field"><span class="label">饲养注意</span>${r.care_tips}</div>` : ''}
    ${fav}
  </div>`;
}

function renderCandidates(r) {
  if (!r.candidates || !r.candidates.length) return '<div class="empty">未匹配到候选</div>';
  const items = r.candidates.map((c) => `
    <div class="cand-item">
      ${c.image_url ? `<img class="cand-img" src="${c.image_url}" alt="">` : ''}
      <div class="cand-info">
        <div class="cand-name">${c.species_name}</div>
        <div class="cand-desc">${c.appearance_desc || ''}</div>
      </div>
      ${token ? `<button class="fav-btn" data-fav-type="1" data-fav-id="${c.id}">收藏</button>` : ''}
    </div>`).join('');
  return `<div class="card"><h3>可能的物种（${r.category || '未知'}）</h3>${items}</div>`;
}

// ============ 店铺 ============
document.querySelectorAll('#page-store .seg-btn').forEach((btn) => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('#page-store .seg-btn').forEach((b) => b.classList.remove('active'));
    btn.classList.add('active');
    currentMode.store = btn.dataset.mode;
    loadStores();
  });
});

async function loadStores() {
  const box = document.getElementById('storeList');
  document.getElementById('storeDetail').innerHTML = '';
  box.innerHTML = '<div class="empty">加载中...</div>';
  try {
    let list;
    if (currentMode.store === 'nearby') {
      const pos = await getLocation();
      list = await api(`/api/v1/stores/nearby?lng=${pos.lng}&lat=${pos.lat}&r=50000`);
    } else {
      list = await api('/api/v1/stores/all');
    }
    if (!list.length) { box.innerHTML = '<div class="empty">暂无店铺</div>'; return; }
    box.innerHTML = list.map((s) => `
      <div class="store-item" data-store-id="${s.id}">
        ${s.cover_url ? `<img class="store-cover" src="${s.cover_url}" alt="">` : ''}
        <div class="store-info">
          <div class="store-name">${s.name}</div>
          <div class="store-sub">${s.address || ''}</div>
          <div class="store-sub">
            ${s.distance != null ? `<span class="store-dist">${s.distance} 米</span>` : ''}
            <span class="store-rating">★ ${s.rating}</span>
          </div>
        </div>
      </div>`).join('');
    document.querySelectorAll('.store-item').forEach((el) => {
      el.addEventListener('click', () => openStore(el.dataset.storeId));
    });
  } catch (e) {
    box.innerHTML = '<div class="empty">' + e.message + '</div>';
  }
}

function getLocation() {
  return new Promise((resolve, reject) => {
    if (!navigator.geolocation) { reject(new Error('浏览器不支持定位，请切换「全部」')); return; }
    navigator.geolocation.getCurrentPosition(
      (pos) => resolve({ lng: pos.coords.longitude, lat: pos.coords.latitude }),
      () => reject(new Error('定位失败，请切换「全部」查看')),
      { timeout: 8000 }
    );
  });
}

async function openStore(id) {
  const box = document.getElementById('storeDetail');
  try {
    const s = await api('/api/v1/stores/' + id);
    const pets = (s.pets || []).map((p) => `
      <div class="pet-item">
        ${(p.image_urls && p.image_urls[0]) ? `<img class="pet-img" src="${p.image_urls[0]}" alt="">` : ''}
        <div class="pet-info">
          <div class="pet-name">${p.pet_name} · ${p.age}</div>
          <div class="pet-price">¥${p.price}</div>
          <div class="pet-comment">店主评价：${p.owner_comment || '暂无'}</div>
          ${token ? `<button class="fav-btn" data-fav-type="2" data-fav-id="${p.id}">收藏</button>` : ''}
        </div>
      </div>`).join('');
    box.innerHTML = `<div class="card">
      <h3>${s.name}</h3>
      <div class="store-sub">${s.address || ''}</div>
      <div class="store-sub"><span class="store-rating">★ ${s.rating}</span> ${s.business_hours || ''} ${s.phone || ''}</div>
      ${s.intro ? `<div class="field" style="margin-top:10px">${s.intro}</div>` : ''}
    </div>
    <div class="card"><h3>店内宠物（${s.pets.length}）</h3>${pets || '<div class="empty">暂无宠物</div>'}</div>
    <button class="back-btn" onclick="closeStore()">返回列表</button>`;
    window.scrollTo({ top: 0 });
  } catch (e) {
    box.innerHTML = '<div class="empty">' + e.message + '</div>';
  }
}

function closeStore() {
  document.getElementById('storeDetail').innerHTML = '';
}

// ============ 我的 ============
document.getElementById('btnLogin').addEventListener('click', async () => {
  const name = document.getElementById('usernameInput').value.trim();
  if (!name) { alert('请输入用户名'); return; }
  try {
    await login(name);
    updateMine();
  } catch (e) {
    alert('登录失败：' + e.message);
  }
});

async function updateMine() {
  const loginBox = document.getElementById('loginBox');
  const favBox = document.getElementById('favBox');
  if (!token) {
    loginBox.classList.remove('hidden');
    favBox.classList.add('hidden');
    return;
  }
  loginBox.classList.add('hidden');
  favBox.classList.remove('hidden');
  await loadFavorites();
}

async function loadFavorites() {
  const box = document.getElementById('favList');
  box.innerHTML = '<div class="empty">加载中...</div>';
  try {
    const list = await api('/api/v1/favorites');
    if (!list.length) { box.innerHTML = '<div class="empty">暂无收藏</div>'; return; }
    box.innerHTML = list.map((f) => `
      <div class="cand-item">
        ${f.image_url ? `<img class="cand-img" src="${f.image_url}" alt="">` : ''}
        <div class="cand-info">
          <div class="cand-name">${f.name}</div>
          <div class="cand-desc">${f.target_type === 1 ? '物种' : '宠物'}</div>
        </div>
        <button class="fav-btn" data-del-type="${f.target_type}" data-del-id="${f.target_id}">取消</button>
      </div>`).join('');
    document.querySelectorAll('#favList [data-del-id]').forEach((el) => {
      el.addEventListener('click', async () => {
        await api(`/api/v1/favorites/${el.dataset.delType}/${el.dataset.delId}`, { method: 'DELETE' });
        loadFavorites();
      });
    });
  } catch (e) {
    box.innerHTML = '<div class="empty">' + e.message + '</div>';
  }
}

// ============ 收藏（事件委托） ============
document.addEventListener('click', async (e) => {
  const btn = e.target.closest('.fav-btn[data-fav-id]');
  if (!btn) return;
  if (!token) { alert('请先到「我的」登录'); return; }
  const type = parseInt(btn.dataset.favType, 10);
  const id = parseInt(btn.dataset.favId, 10);
  try {
    await api('/api/v1/favorites', { method: 'POST', body: JSON.stringify({ target_type: type, target_id: id }) });
    btn.textContent = '已收藏';
    btn.disabled = true;
  } catch (err) {
    alert('收藏失败：' + err.message);
  }
});

// 初始化
updateMine();
