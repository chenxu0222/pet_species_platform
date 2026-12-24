const api = require('../../utils/api.js');
const app = getApp();

Page({
  data: {
    imagePath: '',
    species: '',
    confidence: 0,
    resultText: '',
    loading: false,
  },
  chooseImage() {
    wx.chooseMedia({
      count: 1,
      mediaType: ['image'],
      success: (res) => {
        this.setData({
          imagePath: res.tempFiles[0].tempFilePath,
          species: '',
          confidence: 0,
          resultText: '',
        });
      },
    });
  },
  async recognize() {
    if (!this.data.imagePath) {
      wx.showToast({ title: '请先选择图片', icon: 'none' });
      return;
    }
    try {
      await api.ensureLogin();
    } catch (e) {
      wx.showToast({ title: '登录失败', icon: 'none' });
      return;
    }
    this.setData({ loading: true, resultText: '', species: '', confidence: 0 });
    wx.showLoading({ title: '识别中...' });
    try {
      const up = await api.upload(this.data.imagePath);
      wx.hideLoading();
      await api.recognizeSSE(up.image_id, (evt) => {
        if (evt.type === 'recognition') {
          this.setData({ species: evt.species, confidence: evt.confidence });
        } else if (evt.type === 'text') {
          this.setData({ resultText: this.data.resultText + evt.delta });
        } else if (evt.type === 'done') {
          this.setData({ loading: false });
        } else if (evt.type === 'error') {
          this.setData({ loading: false });
          wx.showToast({ title: evt.message, icon: 'none' });
        }
      });
    } catch (e) {
      wx.hideLoading();
      this.setData({ loading: false });
      wx.showToast({ title: '识别失败', icon: 'none' });
    }
  },
});
