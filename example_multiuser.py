"""
多用户示例：多目标同时测距
"""
import numpy as np
import matplotlib.pyplot as plt

# 导入模块
from chirp_generator import ChirpGenerator
from pn_codes import PNCodeGenerator
from modulation import ChirpCDMA_Modulator, ChirpCDMA_Demodulator
from ranging import ChirpCDMA_Ranging

print("=" * 60)
print("Chirp-CDMA 多用户测距演示")
print("=" * 60)

# 参数配置
FS = 2e9
T = 1e-3
B = 100e6
NUM_USERS = 3  # 3 个用户/目标

# 初始化
chirp_gen = ChirpGenerator(fs=FS, T=T, B=B)
pn_gen = PNCodeGenerator()

# 生成正交码组
print("\n[1] 生成正交 PN 码组...")
pn_codes = pn_gen.generate_orthogonal_set(NUM_USERS, 2**6)
for i, code in enumerate(pn_codes):
    print(f"   - 用户 {i+1} 码长度: {len(code)}")

# 2. 准备多用户数据
print("\n[2] 准备多用户数据...")
data_list = [[1, 0, 1], [1, 1, 0], [0, 1, 1]]
target_distances = [10.0, 25.0, 40.0]  # 3 个目标距离

print(f"   - 用户 1: 数据={data_list[0]}, 距离={target_distances[0]}m")
print(f"   - 用户 2: 数据={data_list[1]}, 距离={target_distances[1]}m")
print(f"   - 用户 3: 数据={data_list[2]}, 距离={target_distances[2]}m")

# 3. 各用户调制
print("\n[3] 多用户调制与混合...")
modulator = ChirpCDMA_Modulator(chirp_gen, pn_codes[0])
tx_signals = []
rx_signals = []

for i, (data, code, dist) in enumerate(zip(data_list, pn_codes, target_distances)):
    modulator.pn_code = code
    tx = modulator.modulate(data)
    tx_signals.append(tx)

    # 模拟回波
    ranging = ChirpCDMA_Ranging(chirp_gen, code)
    rx, _ = ranging.simulate_target(tx, dist, snr_db=20 - i*3)
    rx_signals.append(rx)

# 混合所有用户信号
combined_rx = np.sum(rx_signals, axis=0)
print(f"   - 混合信号长度: {len(combined_rx)}")

# 4. 多用户测距
print("\n[4] 多用户测距...")
all_distances = []
chirp_only = chirp_gen.generate_linear()

for i, (code, true_dist) in enumerate(zip(pn_codes, target_distances)):
    ranging = ChirpCDMA_Ranging(chirp_gen, code)

    # 简单：使用该用户的发射信号作为参考
    est_dist, _, _ = ranging.estimate_range(combined_rx, tx_signals[i])
    all_distances.append(est_dist)

    error = abs(est_dist - true_dist)
    print(f"   - 用户 {i+1}: 估计={est_dist:.2f}m, 真实={true_dist:.2f}m, 误差={error:.3f}m")

# 5. 多用户解调
print("\n[5] 多用户解调...")
demodulator = ChirpCDMA_Demodulator(chirp_gen, pn_codes[0])
all_decoded = demodulator.demodulate_multiuser(combined_rx, len(data_list[0]), pn_codes)

for i, (decoded, original) in enumerate(zip(all_decoded, data_list)):
    print(f"   - 用户 {i+1}: 原始={original}, 解调={decoded}")

# 6. 可视化
print("\n[6] 生成可视化...")
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# 混合信号
axes[0, 0].plot(np.abs(combined_rx[:len(chirp_only)*2]))
axes[0, 0].set_title('混合接收信号幅度')

# 各用户匹配滤波
colors = ['r', 'g', 'b']
for i, (tx, color) in enumerate(zip(tx_signals, colors)):
    corr = np.correlate(combined_rx, np.conj(tx), mode='valid')
    axes[0, 1].plot(np.abs(corr), color=color, label=f'用户{i+1}', alpha=0.7)
axes[0, 1].set_title('各用户匹配滤波输出')
axes[0, 1].legend()

# 测距结果
user_indices = np.arange(NUM_USERS)
width = 0.35
axes[1, 0].bar(user_indices - width/2, target_distances, width, label='真实距离')
axes[1, 0].bar(user_indices + width/2, all_distances, width, label='估计距离')
axes[1, 0].set_xlabel('用户')
axes[1, 0].set_ylabel('距离 (m)')
axes[1, 0].set_title('测距结果对比')
axes[1, 0].legend()
axes[1, 0].set_xticks(user_indices)

# 测距误差
errors = [abs(a - b) for a, b in zip(all_distances, target_distances)]
axes[1, 1].bar(user_indices, errors, color='orange')
axes[1, 1].set_xlabel('用户')
axes[1, 1].set_ylabel('误差 (m)')
axes[1, 1].set_title('测距误差')
axes[1, 1].set_xticks(user_indices)

plt.tight_layout()
plt.savefig('chirp_cdma_multiuser.png', dpi=150)
print("   - 图表已保存至: chirp_cdma_multiuser.png")

print("\n" + "=" * 60)
print("多用户演示完成！")
print("=" * 60)

