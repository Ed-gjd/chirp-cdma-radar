"""
同步模块
"""
import numpy as np

class ChirpCDMA_Synchronizer:
    """Chirp-CDMA 同步器"""

    def __init__(self, chirp_generator, pn_code):
        self.chirp_gen = chirp_generator
        self.pn_code = pn_code
        self.chirp_ref = chirp_generator.generate_linear()

    def coarse_synchronization(self, received, search_range=None):
        """
        粗同步：基于 chirp 相关
        """
        if search_range is None:
            search_range = len(received)

        # 分段搜索
        corr = np.correlate(received[:search_range], np.conj(self.chirp_ref), mode='full')
        coarse_idx = np.argmax(np.abs(corr))

        return coarse_idx, np.abs(corr)

    def fine_synchronization(self, received, coarse_idx, search_window=50):
        """
        精同步：基于 PN 码相位
        """
        # 提取粗同步附近的信号
        start = max(0, coarse_idx - search_window)
        end = min(len(received), coarse_idx + len(self.chirp_ref) + search_window)
        window = received[start:end]

        # 多相位试探
        best_phase = 0
        best_corr = 0

        pn_upsampled = np.repeat(self.pn_code, int(len(self.chirp_ref)/len(self.pn_code)) + 1)
        pn_upsampled = pn_upsampled[:len(self.chirp_ref)]

        for phase_offset in range(-search_window, search_window):
            if phase_offset + len(self.chirp_ref) > len(window):
                continue
            if phase_offset < 0:
                continue

            shifted = window[phase_offset:phase_offset+len(self.chirp_ref)]

            # 两级相关
            c1 = np.correlate(shifted, np.conj(self.chirp_ref))
            if len(c1) == 0:
                continue
            c2 = np.correlate(c1, pn_upsampled)

            if len(c2) > 0 and np.max(np.abs(c2)) > best_corr:
                best_corr = np.max(np.abs(c2))
                best_phase = phase_offset

        return start + best_phase, best_corr

    def doppler_estimation(self, received, sync_idx, doppler_range=(-10e3, 10e3), num_steps=50):
        """
        Doppler 频偏估计
        """
        segment = received[sync_idx:sync_idx+len(self.chirp_ref)]
        if len(segment) < len(self.chirp_ref):
            segment = np.pad(segment, (0, len(self.chirp_ref) - len(segment)))

        doppler_freqs = np.linspace(doppler_range[0], doppler_range[1], num_steps)
        best_doppler = 0
        best_corr = 0

        for fd in doppler_freqs:
            # 生成 Doppler 补偿后的 chirp
            t = np.linspace(0, len(self.chirp_ref)/self.chirp_gen.fs, len(self.chirp_ref))
            doppler_chirp = self.chirp_ref * np.exp(1j * 2 * np.pi * fd * t)

            corr = np.abs(np.correlate(segment, np.conj(doppler_chirp)))
            if len(corr) > 0 and corr[0] > best_corr:
                best_corr = corr[0]
                best_doppler = fd

        return best_doppler, best_corr

    def full_sync(self, received):
        """
        完整同步流程
        """
        # 粗同步
        coarse_idx, coarse_corr = self.coarse_synchronization(received)

        # 精同步
        fine_idx, fine_corr = self.fine_synchronization(received, coarse_idx)

        # Doppler 估计
        doppler, doppler_corr = self.doppler_estimation(received, fine_idx)

        return {
            'coarse_idx': coarse_idx,
            'fine_idx': fine_idx,
            'doppler': doppler,
            'coarse_corr': coarse_corr,
            'fine_corr': fine_corr,
            'doppler_corr': doppler_corr
        }

