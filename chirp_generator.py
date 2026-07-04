"""
Chirp 信号生成模块
"""
import numpy as np

class ChirpGenerator:
    """Chirp 信号生成器"""

    def __init__(self, fs=1e9, T=1e-3, B=100e6):
        """
        初始化
        fs: 采样率 (Hz)
        T: chirp 持续时间 (s)
        B: 扫频带宽 (Hz)
        """
        self.fs = fs
        self.T = T
        self.B = B
        self.t = np.linspace(0, T, int(T*fs), endpoint=False)

    def generate_linear(self, direction='up'):
        """
        生成线性调频 chirp
        direction: 'up' (升频) 或 'down' (降频)
        """
        k = self.B / self.T  # 调频斜率
        if direction == 'down':
            k = -k

        chirp = np.exp(1j * np.pi * k * self.t**2)
        return chirp

    def generate_nonlinear(self, type='quadratic'):
        """生成非线性 chirp（可选）"""
        if type == 'quadratic':
            k = self.B / self.T
            chirp = np.exp(1j * np.pi * k * self.t**3)
            return chirp
        else:
            return self.generate_linear()

