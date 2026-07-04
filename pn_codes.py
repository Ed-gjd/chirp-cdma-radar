"""
PN 码生成模块
"""
import numpy as np

class PNCodeGenerator:
    """PN 码生成器"""

    def __init__(self, seed=42):
        self.seed = seed
        np.random.seed(seed)

    def generate_m_sequence(self, degree):
        """
        生成 m 序列（最大长度序列）
        degree: 移位寄存器级数
        """
        # 常用反馈系数 (degree: feedback taps)
        feedback_table = {
            3: [3, 2],
            4: [4, 3],
            5: [5, 3],
            6: [6, 5],
            7: [7, 6],
            8: [8, 6, 5, 4],
            9: [9, 5],
            10: [10, 7]
        }

        if degree not in feedback_table:
            raise ValueError(f"Degree {degree} not in pre-defined table")

        taps = feedback_table[degree]
        n = 2**degree - 1
        register = [1] * degree  # 初始全 1
        sequence = []

        for _ in range(n):
            output = register[-1]
            feedback = 0
            for tap in taps:
                feedback ^= register[tap - 1]
            register = [feedback] + register[:-1]
            sequence.append(output)

        return np.array(sequence) * 2 - 1  # 转为 ±1

    def generate_gold_sequence(self, degree):
        """
        生成 Gold 序列
        """
        m1 = self.generate_m_sequence(degree)
        m2 = self.generate_m_sequence(degree)
        # 循环移位
        gold = []
        for shift in range(len(m1)):
            m2_shifted = np.roll(m2, shift)
            gold_seq = m1 * m2_shifted
            gold.append(gold_seq)
        return gold

    def generate_random_binary(self, length):
        """生成随机二进制序列"""
        return np.random.choice([-1, 1], length)

    def generate_orthogonal_set(self, num_codes, code_length):
        """生成正交码组"""
        # Walsh-Hadamard 码（简化版）
        codes = []
        for i in range(num_codes):
            code = np.zeros(code_length)
            binary = np.binary_repr(i, width=int(np.ceil(np.log2(num_codes))))
            # 简化的 Walsh 码生成
            for j in range(code_length):
                parity = bin(j & i).count('1') % 2
                code[j] = 1 if parity == 0 else -1
            codes.append(code)
        return codes

