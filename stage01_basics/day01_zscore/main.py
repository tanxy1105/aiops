"""第一课：根据历史 CPU 使用率计算 Z-Score。"""
import argparse
import math
from statistics import mean, pstdev

HISTORY = [28, 30, 32, 29, 31, 27, 33, 30, 29, 31]
RECENT = [30, 32, 70, 75, 31, 29]


def baseline(history):
    """计算固定历史基线（总体标准差）。"""
    if not history or not all(math.isfinite(x) for x in history):
        raise ValueError('历史数据必须非空且为有限数值')
    return mean(history), pstdev(history)


def zscore(value, mu, sigma):
    """标准差为零时无法计算 Z-Score；不把它误判为正常。"""
    if not all(math.isfinite(x) for x in (value, mu, sigma)) or sigma <= 0:
        raise ValueError('Z-Score 需要有限数值及正标准差')
    return (value - mu) / sigma


def is_anomaly(score, threshold=3):
    if not math.isfinite(threshold) or threshold <= 0:
        raise ValueError('阈值必须为正有限数值')
    return abs(score) > threshold


def main():
    parser = argparse.ArgumentParser(description='CPU Z-Score 异常检测实验')
    parser.add_argument('--threshold', type=float, default=3)
    args = parser.parse_args()
    mu, sigma = baseline(HISTORY)
    print(f'历史平均值: {mu:.2f}; 标准差: {sigma:.2f}')
    print(f'检测阈值: {args.threshold:g}')
    for value in RECENT:
        score = zscore(value, mu, sigma)
        status = '异常' if is_anomaly(score, args.threshold) else '正常'
        print(f'CPU={value}% Z-Score={score:.2f} 状态={status}')


if __name__ == '__main__':
    main()
