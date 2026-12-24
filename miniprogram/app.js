App({
  globalData: {
    // 后端地址：真机调试时需改为局域网 IP 或已备案域名（小程序要求 https）
    baseUrl: 'http://127.0.0.1:8000',
    token: '',
    userId: 0,
  },
  onLaunch() {
    this.globalData.token = wx.getStorageSync('token') || '';
    this.globalData.userId = wx.getStorageSync('userId') || 0;
  },
});
