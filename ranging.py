"""
测距模块
"""
import numpy as np

class ChirpCDMA_Ranging:
    """Chirp-CDMA 测距系统"""

    def __init__(self, chirp_generator, pn_code, c=3e8):
        self.chirp_gen = chirp_generator
        self.pn_code = pn_code
        self.c = c  # 光速

    def simulate_target(self, tx_signal, distance, snr_db=20):
        """
        模拟目标回波
        """
        # 计算延迟
        delay = 2 * distance / self.c
        delay_samples = int(delay * self.chirp_gen.fs)

        # 延迟信号
        rx_signal = np.roll(tx_signal, delay_samples)

        # 添加衰减
        attenuation = 1 / (distance**2) if distance > 0 else 1
        rx_signal = rx_signal * attenuation

        # 添加噪声
        noise_power = 10**(-snr_db/10)
        noise = np.sqrt(noise_power/2) * (np.random.randn(len(rx_signal))
                                         + 1j*np.random.randn(len(rx_signal)))
        rx_signal = rx_signal + noise

        return rx_signal, delay_samples

    def estimate_range(self, rx_signal, tx_signal):
        """
        距离估计
        """
        # 匹配滤波
        corr = np.correlate(rx_signal, np.conj(tx_signal), mode='full')
        corr_amp = np.abs(corr)

        # 峰值检测
        peak_idx = np.argmax(corr_amp)

        # 转换为距离
        time_delay = peak_idx / self.chirp_gen.fs
        distance = (time_delay * self.c) / 2

        return distance, peak_idx, corr_amp

    def multiuser_ranging(self, rx_signal, tx_signals, pn_code_list):
        """
        多用户测距
        """
        ranges = []
        for tx, code in zip(tx_signals, pn_code_list):
            distance, _, _ = self.estimate_range(rx_signal, tx)
            ranges.append(distance)
        return ranges


class RangeProcessor:
    """测距后处理"""

    def __init__(self, window_size=10):
        self.window_size = window_size
        self.history = []

    def moving_average(self, new_value):
        """滑动平均滤波"""
        self.history.append(new_value)
        if len(self.history) > self.window_size:
            self.history.pop(0)
        return np.mean(self.history)

    def kalman_filter(self, new_value, R=0.1):
        """卡尔曼滤波（简化版）"""
        if not hasattr(self, 'k_estimate'):
            self.k_estimate = new_value
            self.k_error = 1.0

        # 预测
        self.k_error = self.k_error + 0.01  # 过程噪声

        # 更新
        kalman_gain = self.k_error / (self.k_error + R)
        self.k_estimate = self.k_estimate + kalman_gain * (new_value - self.k_estimate)
        self.k_error = (1 - kalman_gain) * self.k_error

        return self.k_estimate

