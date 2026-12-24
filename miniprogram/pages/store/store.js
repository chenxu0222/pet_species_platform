const api = require('../../utils/api.js');

Page({
  data: {
    lng: 0,
    lat: 0,
    stores: [],
    store: null,
    loading: false,
    showAll: false,
  },
  onLoad() {
    this.getLocation();
  },
  showNearby() {
    if (!this.data.showAll) return;
    this.setData({ showAll: false });
    if (this.data.lng) {
      this.loadStores();
    } else {
      this.getLocation();
    }
  },
  showAllStores() {
    if (this.data.showAll) return;
    this.setData({ showAll: true });
    this.loadAllStores();
  },
  async loadAllStores() {
    this.setData({ loading: true });
    try {
      const r = await api.allStores();
      this.setData({ stores: r });
      if (!r.length) {
        wx.showToast({ title: '暂无店铺', icon: 'none' });
      }
    } catch (e) {
      wx.showToast({ title: '加载失败', icon: 'none' });
    }
    this.setData({ loading: false });
  },
  getLocation() {
    wx.getLocation({
      type: 'gcj02',
      success: (res) => {
        this.setData({ lng: res.longitude, lat: res.latitude });
        this.loadStores();
      },
      fail: () => {
        // 无定位权限时用默认坐标（上海）
        this.setData({ lng: 121.47, lat: 31.23 });
        this.loadStores();
      },
    });
  },
  async loadStores() {
    this.setData({ loading: true });
    try {
      const r = await api.nearbyStores(this.data.lng, this.data.lat);
      this.setData({ stores: r });
      if (!r.length) {
        wx.showToast({ title: '附近暂无宠物店', icon: 'none' });
      }
    } catch (e) {
      wx.showToast({ title: '加载失败', icon: 'none' });
    }
    this.setData({ loading: false });
  },
  async openStore(e) {
    const id = e.currentTarget.dataset.id;
    try {
      const r = await api.getStore(id);
      this.setData({ store: r });
    } catch (err) {
      wx.showToast({ title: '加载店铺失败', icon: 'none' });
    }
  },
  closeStore() {
    this.setData({ store: null });
  },
  async fav(e) {
    const id = e.currentTarget.dataset.id;
    try {
      await api.ensureLogin();
      await api.addFavorite(2, id);
      wx.showToast({ title: '已收藏', icon: 'success' });
    } catch (err) {
      wx.showToast({ title: '收藏失败', icon: 'none' });
    }
  },
});
