const api = require('../../utils/api.js');

Page({
  data: {
    loggedIn: false,
    favorites: [],
    loading: false,
  },
  onShow() {
    const app = getApp();
    this.setData({ loggedIn: !!app.globalData.token });
    if (app.globalData.token) {
      this.loadFavorites();
    }
  },
  async login() {
    try {
      await api.login();
      this.setData({ loggedIn: true });
      this.loadFavorites();
      wx.showToast({ title: '登录成功', icon: 'success' });
    } catch (e) {
      wx.showToast({ title: '登录失败', icon: 'none' });
    }
  },
  async loadFavorites() {
    this.setData({ loading: true });
    try {
      const r = await api.getFavorites();
      this.setData({ favorites: r });
    } catch (e) {
      /* ignore */
    }
    this.setData({ loading: false });
  },
  async remove(e) {
    const { type, id } = e.currentTarget.dataset;
    try {
      await api.removeFavorite(type, id);
      this.loadFavorites();
    } catch (err) {
      wx.showToast({ title: '操作失败', icon: 'none' });
    }
  },
});
