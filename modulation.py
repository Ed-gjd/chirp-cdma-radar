"""
Chirp-CDMA 调制解调模块
"""
import numpy as np

class ChirpCDMA_Modulator:
    """Chirp-CDMA 调制器"""

    def __init__(self, chirp_generator, pn_code):
        self.chirp_gen = chirp_generator
        self.pn_code = pn_code

    def modulate(self, data_bits):
        """
        调制：数据位 → Chirp-CDMA 信号
        """
        chirp = self.chirp_gen.generate_linear()
        signal = np.array([], dtype=np.complex64)

        # 上采样 PN 码到 chirp 长度
        pn_upsampled = np.repeat(self.pn_code, int(len(chirp)/len(self.pn_code)) + 1)
        pn_upsampled = pn_upsampled[:len(chirp)]

        for bit in data_bits:
            # BPSK 调制 + Chirp + PN 码
            bit_mod = -1 if bit == 0 else 1
            symbol = chirp * pn_upsampled * bit_mod
            signal = np.concatenate([signal, symbol])

        return signal

    def modulate_multiuser(self, data_bits_list, pn_code_list):
        """
        多用户调制
        """
        signals = []
        for data, code in zip(data_bits_list, pn_code_list):
            self.pn_code = code
            signal = self.modulate(data)
            signals.append(signal)

        # 叠加（假设时间同步）
        combined = np.sum(signals, axis=0)
        return combined, signals


class ChirpCDMA_Demodulator:
    """Chirp-CDMA 解调器"""

    def __init__(self, chirp_generator, pn_code):
        self.chirp_gen = chirp_generator
        self.pn_code = pn_code

    def pulse_compress(self, received):
        """
        Chirp 脉冲压缩
        """
        chirp_ref = self.chirp_gen.generate_linear()
        compressed = np.correlate(received, np.conj(chirp_ref), mode='full')
        return compressed

    def despread(self, compressed):
        """
        PN 码解扩
        """
        chirp_ref = self.chirp_gen.generate_linear()
        pn_upsampled = np.repeat(self.pn_code, int(len(chirp_ref)/len(self.pn_code)) + 1)
        pn_upsampled = pn_upsampled[:len(chirp_ref)]

        despread = np.correlate(compressed, pn_upsampled, mode='full')
        return despread

    def demodulate(self, received, num_bits):
        """
        解调：接收信号 → 数据位
        """
        # 1. 脉冲压缩
        compressed = self.pulse_compress(received)

        # 2. 分段解扩
        chirp_len = len(self.chirp_gen.generate_linear())
        decoded_bits = []

        for i in range(num_bits):
            start = i * chirp_len
            end = (i + 1) * chirp_len + chirp_len - 1
            segment = compressed[start:end] if end < len(compressed) else compressed[start:]

            if len(segment) > 0:
                pn_upsampled = np.repeat(self.pn_code, int(chirp_len/len(self.pn_code)) + 1)
                pn_upsampled = pn_upsampled[:chirp_len]

                corr = np.correlate(segment, pn_upsampled, mode='valid')
                if len(corr) > 0:
                    bit = 0 if np.real(corr[np.argmax(np.abs(corr))]) < 0 else 1
                    decoded_bits.append(bit)
                else:
                    decoded_bits.append(0)

        return decoded_bits

    def demodulate_multiuser(self, received, num_bits, pn_code_list):
        """
        多用户解调（简单版本）
        """
        all_decoded = []
        for code in pn_code_list:
            self.pn_code = code
            decoded = self.demodulate(received, num_bits)
            all_decoded.append(decoded)
        return all_decoded

