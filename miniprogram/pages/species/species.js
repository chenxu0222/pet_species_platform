const api = require('../../utils/api.js');

Page({
  data: {
    input: '',
    mode: 'name', // name=按名称 describe=按描述
    result: null,
    candidates: [],
    keywords: '',
    loading: false,
  },
  onInput(e) { this.setData({ input: e.detail.value }); },
  setMode(e) {
    this.setData({ mode: e.currentTarget.dataset.mode, result: null, candidates: [] });
  },
  async search() {
    const kw = this.data.input.trim();
    if (!kw) {
      wx.showToast({ title: '请输入内容', icon: 'none' });
      return;
    }
    this.setData({ loading: true, result: null, candidates: [] });
    try {
      if (this.data.mode === 'name') {
        const r = await api.getSpecies(kw);
        this.setData({ result: r });
      } else {
        const r = await api.describe(kw);
        this.setData({ candidates: r.candidates, keywords: r.keywords });
        if (!r.candidates || !r.candidates.length) {
          wx.showToast({ title: '未匹配到候选', icon: 'none' });
        }
      }
    } catch (e) {
      wx.showToast({ title: '查询失败', icon: 'none' });
    }
    this.setData({ loading: false });
  },
  async fav(e) {
    const id = e.currentTarget.dataset.id;
    try {
      await api.ensureLogin();
      await api.addFavorite(1, id);
      wx.showToast({ title: '已收藏', icon: 'success' });
    } catch (err) {
      wx.showToast({ title: '收藏失败', icon: 'none' });
    }
  },
});
