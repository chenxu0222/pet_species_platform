// 请求封装：登录、通用请求、上传、SSE 流式识别
const app = getApp();

function request(path, { method = 'GET', data = {}, auth = true } = {}) {
  return new Promise((resolve, reject) => {
    const header = { 'Content-Type': 'application/json' };
    if (auth && app.globalData.token) {
      header.Authorization = 'Bearer ' + app.globalData.token;
    }
    wx.request({
      url: app.globalData.baseUrl + path,
      method,
      data,
      header,
      success(res) {
        if (res.statusCode >= 200 && res.statusCode < 300) {
          resolve(res.data);
        } else if (res.statusCode === 401) {
          // token 失效，重新登录后重试一次
          login().then(() => request(path, { method, data, auth })).then(resolve).catch(reject);
        } else {
          reject(res);
        }
      },
      fail: reject,
    });
  });
}

function login() {
  return new Promise((resolve, reject) => {
    wx.login({
      success(res) {
        if (!res.code) return reject(new Error('wx.login 无 code'));
        request('/api/v1/auth/login', {
          method: 'POST',
          data: { code: res.code },
          auth: false,
        }).then((r) => {
          wx.setStorageSync('token', r.token);
          wx.setStorageSync('userId', r.user_id);
          app.globalData.token = r.token;
          app.globalData.userId = r.user_id;
          resolve(r);
        }).catch(reject);
      },
      fail: reject,
    });
  });
}

function ensureLogin() {
  return app.globalData.token ? Promise.resolve(app.globalData.token) : login();
}

function upload(filePath) {
  return new Promise((resolve, reject) => {
    wx.uploadFile({
      url: app.globalData.baseUrl + '/api/v1/upload',
      filePath,
      name: 'file',
      header: { Authorization: 'Bearer ' + app.globalData.token },
      success(res) {
        try {
          resolve(JSON.parse(res.data));
        } catch (e) {
          reject(e);
        }
      },
      fail: reject,
    });
  });
}

function arrayBufferToStr(buf) {
  const bytes = new Uint8Array(buf);
  let binary = '';
  const chunk = 0x8000;
  for (let i = 0; i < bytes.length; i += chunk) {
    binary += String.fromCharCode.apply(null, bytes.subarray(i, i + chunk));
  }
  try {
    return decodeURIComponent(escape(binary));
  } catch (e) {
    return binary;
  }
}

// SSE 流式识别：onEvent 逐条收到 {type, ...}
function recognizeSSE(imageId, onEvent) {
  return new Promise((resolve, reject) => {
    let buffer = '';
    const task = wx.request({
      url: app.globalData.baseUrl + '/api/v1/recognize',
      method: 'POST',
      data: { image_id: imageId },
      header: {
        'Content-Type': 'application/json',
        Authorization: 'Bearer ' + app.globalData.token,
      },
      enableChunked: true,
      success: resolve,
      fail: reject,
    });
    task.onChunkReceived((res) => {
      buffer += arrayBufferToStr(res.data);
      let idx;
      while ((idx = buffer.indexOf('\n\n')) !== -1) {
        const block = buffer.slice(0, idx);
        buffer = buffer.slice(idx + 2);
        const line = block.split('\n').find((l) => l.startsWith('data:'));
        if (!line) continue;
        const payload = line.slice(5).trim();
        if (!payload) continue;
        try {
          onEvent(JSON.parse(payload));
        } catch (e) { /* 忽略解析失败 */ }
      }
    });
  });
}

// ---- 业务 API ----
function getSpecies(name) {
  return request('/api/v1/species/' + encodeURIComponent(name));
}

function describe(description) {
  return request('/api/v1/species/describe', { method: 'POST', data: { description } });
}

function nearbyStores(lng, lat, r = 5000) {
  return request(`/api/v1/stores/nearby?lng=${lng}&lat=${lat}&r=${r}`);
}

function allStores() {
  return request('/api/v1/stores/all');
}

function getStore(id) {
  return request('/api/v1/stores/' + id);
}

function getFavorites() {
  return request('/api/v1/favorites');
}

function addFavorite(targetType, targetId) {
  return request('/api/v1/favorites', {
    method: 'POST',
    data: { target_type: targetType, target_id: targetId },
  });
}

function removeFavorite(targetType, targetId) {
  return request(`/api/v1/favorites/${targetType}/${targetId}`, { method: 'DELETE' });
}

module.exports = {
  request, login, ensureLogin, upload, recognizeSSE,
  getSpecies, describe, nearbyStores, allStores, getStore,
  getFavorites, addFavorite, removeFavorite,
};
