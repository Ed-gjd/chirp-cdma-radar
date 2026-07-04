"""
基本示例：单用户 Chirp-CDMA 测距
"""
import numpy as np
import matplotlib.pyplot as plt

# 导入我们的模块
from chirp_generator import ChirpGenerator
from pn_codes import PNCodeGenerator
from modulation import ChirpCDMA_Modulator, ChirpCDMA_Demodulator
from ranging import ChirpCDMA_Ranging, RangeProcessor
from synchronization import ChirpCDMA_Synchronizer

# 参数配置
FS = 2e9        # 采样率 2GHz
T = 1e-3       # Chirp 持续时间 1ms
B = 100e6      # 扫频带宽 100MHz
PN_DEGREE = 6  # PN 码级数

print("=" * 60)
print("Chirp-CDMA 测距系统演示")
print("=" * 60)

# 1. 初始化组件
print("\n[1] 初始化组件...")
chirp_gen = ChirpGenerator(fs=FS, T=T, B=B)
pn_gen = PNCodeGenerator()
pn_code = pn_gen.generate_m_sequence(PN_DEGREE)

print(f"   - Chirp 采样点: {len(chirp_gen.t)}")
print(f"   - PN 码长度: {len(pn_code)}")

# 2. 生成发射信号
print("\n[2] 生成发射信号...")
modulator = ChirpCDMA_Modulator(chirp_gen, pn_code)
data_bits = [1, 0, 1, 1]  # 测试数据
tx_signal = modulator.modulate(data_bits)

print(f"   - 数据位: {data_bits}")
print(f"   - 发射信号长度: {len(tx_signal)}")

# 3. 模拟目标
print("\n[3] 模拟目标回波...")
target_distance = 15.0  # 15 米
snr_db = 15.0

ranging = ChirpCDMA_Ranging(chirp_gen, pn_code)
rx_signal, true_delay_samples = ranging.simulate_target(tx_signal, target_distance, snr_db)

true_distance = (true_delay_samples / FS) * 3e8 / 2
print(f"   - 目标距离: {target_distance} m")
print(f"   - 理论延迟: {true_delay_samples} 采样点")
print(f"   - 理论距离: {true_distance:.2f} m")

# 4. 同步
print("\n[4] 信号同步...")
sync = ChirpCDMA_Synchronizer(chirp_gen, pn_code)
sync_result = sync.full_sync(rx_signal)

print(f"   - 粗同步索引: {sync_result['coarse_idx']}")
print(f"   - 精同步索引: {sync_result['fine_idx']}")
print(f"   - Doppler 频偏: {sync_result['doppler']:.1f} Hz")

# 5. 测距
print("\n[5] 距离估计...")
chirp_only = chirp_gen.generate_linear()
estimated_distance, peak_idx, corr = ranging.estimate_range(rx_signal, chirp_only)

error = abs(estimated_distance - target_distance)
print(f"   - 估计距离: {estimated_distance:.3f} m")
print(f"   - 真实距离: {target_distance:.3f} m")
print(f"   - 误差: {error:.6f} m ({error*1000:.3f} mm)")

# 6. 解调（可选）
print("\n[6] 数据解调...")
demodulator = ChirpCDMA_Demodulator(chirp_gen, pn_code)
decoded_bits = demodulator.demodulate(rx_signal, len(data_bits))

print(f"   - 原始数据: {data_bits}")
print(f"   - 解调数据: {decoded_bits}")

# 7. 可视化
print("\n[7] 生成可视化...")
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# 发射信号频谱
axes[0, 0].plot(np.fft.fftfreq(len(chirp_only), 1/FS)[:len(chirp_only)//2],
               np.abs(np.fft.fft(chirp_only))[:len(chirp_only)//2])
axes[0, 0].set_title('发射信号频谱')
axes[0, 0].set_xlabel('频率 (Hz)')
axes[0, 0].set_xlim(0, FS/2)

# 接收信号时域
axes[0, 1].plot(np.abs(rx_signal[:len(chirp_only)*2]))
axes[0, 1].set_title('接收信号幅度')
axes[0, 1].set_xlabel('采样点')

# 相关输出
axes[1, 0].plot(corr)
axes[1, 0].axvline(peak_idx, color='r', linestyle='--', label='峰值')
axes[1, 0].set_title('匹配滤波输出')
axes[1, 0].set_xlabel('采样点')
axes[1, 0].legend()

# 误差图（如果有多次测量）
axes[1, 1].text(0.5, 0.5, f'测距误差: {error*1000:.3f} mm',
               ha='center', va='center', fontsize=14)
axes[1, 1].set_title('性能指标')
axes[1, 1].axis('off')

plt.tight_layout()
plt.savefig('chirp_cdma_demo.png', dpi=150)
print("   - 图表已保存至: chirp_cdma_demo.png")

print("\n" + "=" * 60)
print("演示完成！")
print("=" * 60)

