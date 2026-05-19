#!/usr/bin/env python3
"""
旋回地层学 Python 分析模板
基于Acycle方法论的完整管线，适用于磁化率/碳氧同位素/伽马等地层指标。
修改 data_path, depth_col, proxy_col, step, output_dir 即可复用。
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy import signal
from scipy.interpolate import interp1d
from scipy.signal import detrend
import matplotlib.gridspec as gridspec
import os
import warnings
warnings.filterwarnings('ignore')
# ============================================================
# 配置区 — 修改这里适配你的数据
# ============================================================

# Step 0: 从已发表文献获取的验证参数（必须先查文献！）
PUBLISHED = {
    'sed_rate': 0.691,       # cm/kyr, 来自 Li et al. (2022) GPC 209
    'reference_ms_mean': 2.15,  # ×10⁻⁸ m³/kg, 参考剖面Kmass均值
    'rock_density': 2700,    # kg/m³, 碳酸盐岩密度
    'periods_kyr': {         # 天文周期 (kyr)
        'E': 405, 'e1': 124, 'e2': 95, 'O2': 29, 'P1': 20.2,
    },
}

CONFIG = {
    'data_path': 'path/to/your/data.xlsx',
    'depth_col': '深度(cm)',
    'proxy_col': '磁化率K[SI]',
    'kmass_col': '质量磁化率Kmass[m³/kg]',  # 需要验证公式！
    'sample_name_col': '样品名',
    'c13_col': 'C13',        # δ¹³C列名（如有）
    'sample_id_col': '样品号',  # 与C13匹配的样品号列
    'interpolation_step': 4.5,      # cm, 接近原始采样间距
    'detrend_method': 'polynomial',  # 'linear' / 'polynomial' / 'segment'
    'detrend_order': 3,
    'mtm_nw': 3,
    'mtm_k': 5,
    'min_period': 10,                # cm
    'max_period': 500,               # cm
    'sed_rate': PUBLISHED['sed_rate'],  # 使用已发表参数！
    'milankovitch_tolerance': 0.25,  # 前寒武纪放宽到25%
    'anomaly_methods': ['iqr', 'rolling', 'global_zscore'],  # 三重检测
    'output_dir': './output/cyclostratigraphy',
}

# 米兰科维奇理论周期 (kyr)
MILANKOVITCH_KYR = PUBLISHED['periods_kyr']

# ============================================================
# 分析函数
# ============================================================

def load_and_clean(filepath, depth_col, proxy_col):
    """加载Excel数据，清理NaN和异常值"""
    df = pd.read_excel(filepath)
    df_clean = df.dropna(subset=[depth_col, proxy_col]).copy()
    df_clean = df_clean.sort_values(depth_col).reset_index(drop=True)
    df_clean = df_clean[df_clean[proxy_col] > 0].copy()
    n_raw = len(df)
    n_clean = len(df_clean)
    d_min = df_clean[depth_col].min()
    d_max = df_clean[depth_col].max()
    print(f"  原始: {n_raw} → 清理后: {n_clean}")
    print(f"  深度: {d_min:.1f} - {d_max:.1f} cm")
    return df_clean


def interpolate_evenly(df, depth_col, proxy_col, step):
    """线性插值到规则间距"""
    depth = df[depth_col].values
    proxy = df[proxy_col].values
    depth_even = np.arange(depth.min(), depth.max(), step)
    f = interp1d(depth, proxy, kind='linear', fill_value='extrapolate')
    proxy_even = f(depth_even)
    print(f"  插值: {len(depth_even)} 点, 间距 {step} cm")
    return depth_even, proxy_even


def remove_trend(depth, proxy, method='polynomial', order=3):
    """去除地层趋势"""
    if method == 'polynomial':
        coeffs = np.polyfit(depth, proxy, order)
        trend = np.polyval(coeffs, depth)
        detrended = proxy - trend
    elif method == 'linear':
        coeffs = np.polyfit(depth, proxy, 1)
        trend = np.polyval(coeffs, depth)
        detrended = proxy - trend
    else:
        detrended = detrend(proxy)
        trend = np.zeros_like(proxy)
    return detrended, trend


def mtm_spectrum(depth, proxy, dt, NW=3, K=None):
    """多锥法(MTM)频谱分析"""
    N = len(proxy)
    proxy_norm = (proxy - np.mean(proxy)) / np.std(proxy)
    if K is None:
        K = int(2 * NW - 1)

    tapers, _ = signal.windows.dpss(N, NW, Kmax=K, return_ratios=True)
    fft_tapers = np.array([np.fft.fft(taper * proxy_norm) for taper in tapers])
    power = np.mean(np.abs(fft_tapers)**2, axis=0)

    freqs = np.fft.fftfreq(N, d=dt)
    pos_mask = freqs > 0
    freqs = freqs[pos_mask]
    power = power[pos_mask]
    periods = 1.0 / freqs
    f_stat = power / np.median(power)

    return freqs, power, periods, f_stat


def find_peaks(periods, power, f_stat, min_period=10, max_period=500):
    """识别显著频谱峰值"""
    mask = (periods >= min_period) & (periods <= max_period)
    p_f, pw_f, fs_f = periods[mask], power[mask], f_stat[mask]

    peaks, _ = signal.find_peaks(pw_f,
                                 height=np.percentile(pw_f, 75),
                                 prominence=np.percentile(pw_f, 50),
                                 distance=5)

    peak_p = p_f[peaks]
    peak_pw = pw_f[peaks]
    peak_fs = fs_f[peaks]

    idx = np.argsort(peak_pw)[::-1]
    return peak_p[idx], peak_pw[idx], peak_fs[idx]


def identify_milankovitch(peak_periods, peak_powers, sed_rate, tolerance=0.15):
    """将观测周期与米兰科维奇理论周期匹配"""
    identified = {}
    for name, kyr in MILANKOVITCH_KYR.items():
        theo_cm = kyr * sed_rate
        for p, pw in zip(peak_periods, peak_powers):
            dev = abs(p - theo_cm) / theo_cm
            if dev < tolerance:
                identified[name] = {
                    'period_cm': p,
                    'theoretical_cm': theo_cm,
                    'kyr': kyr,
                    'power': pw,
                    'deviation_pct': dev * 100,
                }
                break
    return identified


# ============================================================
# Nature风格绘图
# ============================================================

NATURE_RC = {
    'font.family': 'sans-serif',
    'font.sans-serif': ['Arial', 'Helvetica', 'DejaVu Sans'],
    'font.size': 7,
    'axes.linewidth': 0.8,
    'axes.spines.right': False,
    'axes.spines.top': False,
    'xtick.major.width': 0.6,
    'ytick.major.width': 0.6,
    'legend.frameon': False,
    'legend.fontsize': 6,
}

COLORS = {
    'primary': '#1A9C6E',
    'secondary': '#E8734A',
    'tertiary': '#2D7DD2',
    'highlight': '#F0B429',
    'dark': '#2C3E50',
}


def plot_nature_style(depth, proxy, detrended, trend,
                      freqs, power, periods, f_stat,
                      peak_periods, peak_powers,
                      identified, cfg):
    """6面板Nature风格图"""
    plt.rcParams.update(NATURE_RC)
    fig = plt.figure(figsize=(183/25.4, 220/25.4))
    gs = gridspec.GridSpec(4, 2, figure=fig, hspace=0.35, wspace=0.3)

    mil_bands = [(v * cfg['sed_rate'], k.split('(')[0].strip(), c)
                 for (k, v), c in zip(MILANKOVITCH_KYR.items(),
                                      [COLORS['highlight'], COLORS['tertiary'],
                                       COLORS['primary'], COLORS['secondary']])]

    # A - Hero: 原始曲线
    ax1 = fig.add_subplot(gs[0, :])
    ax1.plot(depth, proxy, color=COLORS['dark'], lw=0.4, alpha=0.8, label='Raw')
    ax1.plot(depth, trend, color=COLORS['secondary'], lw=1.0, ls='--', label='Trend')
    ax1.set_xlabel('Depth (cm)')
    ax1.set_ylabel('κ (SI)')
    ax1.set_title('A. Raw Magnetic Susceptibility', fontweight='bold', loc='left')
    ax1.legend(loc='upper right')

    # B - 去趋势
    ax2 = fig.add_subplot(gs[1, 0])
    ax2.plot(depth, detrended, color=COLORS['primary'], lw=0.5)
    ax2.axhline(0, color='gray', ls='-', lw=0.5)
    ax2.fill_between(depth, detrended, 0, where=detrended > 0,
                     color=COLORS['primary'], alpha=0.3, interpolate=True)
    ax2.fill_between(depth, detrended, 0, where=detrended < 0,
                     color=COLORS['secondary'], alpha=0.3, interpolate=True)
    ax2.set_xlabel('Depth (cm)')
    ax2.set_ylabel('Detrended κ (SI)')
    ax2.set_title('B. Detrended Record', fontweight='bold', loc='left')

    # C - MTM功率谱
    ax3 = fig.add_subplot(gs[1, 1])
    ax3.semilogy(1/freqs, power, color=COLORS['dark'], lw=0.6)
    for p, pw in zip(peak_periods[:5], peak_powers[:5]):
        if p < cfg['max_period']:
            ax3.axvline(p, color=COLORS['secondary'], ls='--', lw=0.5, alpha=0.7)
            ax3.annotate(f'{p:.0f}', xy=(p, pw), xytext=(p+15, pw*1.5),
                        fontsize=5, arrowprops=dict(arrowstyle='->', lw=0.5,
                        color=COLORS['secondary']))
    for period, label, color in mil_bands:
        ax3.axvline(period, color=color, ls=':', lw=0.8, alpha=0.6)
    ax3.set_xlabel('Period (cm)')
    ax3.set_ylabel('Power')
    ax3.set_title('C. MTM Power Spectrum', fontweight='bold', loc='left')
    ax3.set_xlim(0, cfg['max_period'])

    # D - F-test
    ax4 = fig.add_subplot(gs[2, 0])
    ax4.semilogy(1/freqs, f_stat, color=COLORS['tertiary'], lw=0.6)
    ax4.axhline(np.percentile(f_stat, 95), color=COLORS['secondary'], ls='--', lw=0.5, label='95%')
    ax4.axhline(np.percentile(f_stat, 99), color=COLORS['highlight'], ls='--', lw=0.5, label='99%')
    ax4.set_xlabel('Period (cm)')
    ax4.set_ylabel('F-statistic')
    ax4.set_title('D. Harmonic F-test', fontweight='bold', loc='left')
    ax4.set_xlim(0, cfg['max_period'])
    ax4.legend(loc='upper right', fontsize=5)

    # E - 演化频谱
    ax5 = fig.add_subplot(gs[2, 1])
    win = 500
    step = 100
    n_win = (len(detrended) - win) // step
    times, main_p = [], []
    for i in range(n_win):
        s, e = i * step, i * step + win
        seg = detrended[s:e]
        fft_r = np.fft.fft(seg)
        f_seg = np.fft.fftfreq(win, d=np.median(np.diff(depth)))
        p_seg = np.abs(fft_r)**2
        pos = f_seg > 0
        periods_seg = 1 / f_seg[pos]
        max_idx = np.argmax(p_seg[pos])
        times.append(depth[s + win//2])
        main_p.append(periods_seg[max_idx])
    ax5.scatter(times, main_p, c=COLORS['primary'], s=10, alpha=0.6, edgecolors='none')
    for period, label, color in mil_bands:
        ax5.axhline(period, color=color, ls=':', lw=0.6, alpha=0.5)
    ax5.set_xlabel('Depth (cm)')
    ax5.set_ylabel('Period (cm)')
    ax5.set_title('E. Evolving Dominant Period', fontweight='bold', loc='left')
    ax5.set_ylim(0, cfg['max_period'])

    # F - 汇总表
    ax6 = fig.add_subplot(gs[3, :])
    ax6.axis('off')
    rows = [[k, f"{v['period_cm']:.0f}", f"{v['theoretical_cm']:.0f}",
             f"{v['deviation_pct']:.1f}%", f"{v['power']:.2e}"]
            for k, v in identified.items()]
    if rows:
        tbl = ax6.table(cellText=rows,
                        colLabels=['Cycle', 'Obs (cm)', 'Theo (cm)', 'Dev', 'Power'],
                        loc='center', cellLoc='center')
        tbl.auto_set_font_size(False)
        tbl.set_fontsize(6)
        tbl.scale(1, 1.8)
        for j in range(5):
            tbl[(0, j)].set_facecolor(COLORS['dark'])
            tbl[(0, j)].set_text_props(color='white', fontweight='bold')
    ax6.set_title('F. Identified Milankovitch Cycles', fontweight='bold', loc='left', pad=20)

    fig.suptitle(f'Cyclostratigraphic Analysis — Sedimentation Rate ~{cfg["sed_rate"]} cm/kyr',
                 fontsize=10, fontweight='bold', y=0.98)

    return fig


# ============================================================
# 主流程
# ============================================================

def main():
    cfg = CONFIG
    os.makedirs(cfg['output_dir'], exist_ok=True)

    print("=" * 60)
    print("旋回地层学 Python 分析")
    print("=" * 60)

    print("\n[1] 加载数据...")
    df = load_and_clean(cfg['data_path'], cfg['depth_col'], cfg['proxy_col'])

    print("\n[2] 均匀插值...")
    depth, proxy = interpolate_evenly(df, cfg['depth_col'], cfg['proxy_col'], cfg['interpolation_step'])

    print("\n[3] 去趋势...")
    detrended, trend = remove_trend(depth, proxy, cfg['detrend_method'], cfg['detrend_order'])

    print("\n[4] MTM频谱分析...")
    freqs, power, periods, f_stat = mtm_spectrum(depth, proxy, cfg['interpolation_step'],
                                                  NW=cfg['mtm_nw'], K=cfg['mtm_k'])

    print("\n[5] 识别显著周期...")
    peak_periods, peak_powers, peak_fstat = find_peaks(periods, power, f_stat,
                                                        cfg['min_period'], cfg['max_period'])
    print("  Top 10:")
    for i, (p, pw, fs) in enumerate(zip(peak_periods[:10], peak_powers[:10], peak_fstat[:10])):
        print(f"    {i+1:2d}. {p:7.1f} cm  power={pw:.2e}  F={fs:.2f}")

    print("\n[6] 匹配米兰科维奇周期...")
    identified = identify_milankovitch(peak_periods, peak_powers,
                                       cfg['sed_rate'], cfg['milankovitch_tolerance'])
    for name, info in identified.items():
        print(f"    • {name}: {info['period_cm']:.0f} cm (theo {info['theoretical_cm']:.0f}, "
              f"dev {info['deviation_pct']:.1f}%)")

    print("\n[7] 绘制图表...")
    fig = plot_nature_style(depth, proxy, detrended, trend,
                            freqs, power, periods, f_stat,
                            peak_periods, peak_powers, identified, cfg)

    for ext in ['svg', 'pdf', 'tiff', 'png']:
        dpi = 600 if ext in ['tiff', 'pdf'] else 300
        fig.savefig(f"{cfg['output_dir']}/cyclostratigraphy.{ext}",
                    dpi=dpi, bbox_inches='tight')
    print(f"  保存到: {cfg['output_dir']}/cyclostratigraphy.{{svg,pdf,tiff,png}}")

    print("\n✓ 完成")


if __name__ == "__main__":
    main()
