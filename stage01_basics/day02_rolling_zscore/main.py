"""第二课：对比固定基线与滑动窗口 Z-Score。"""
import argparse
import math

from stage01_basics.day01_zscore.main import baseline, zscore, is_anomaly

CPU = [28, 30, 32, 29, 31, 48, 50, 52, 49, 51, 50, 52, 49, 51, 80, 50]


def detect(values, window_size=5, threshold=3, dynamic=True):
    """返回每个采样点的基线、评分和状态；当前点不参与自身基线。"""
    if type(window_size) is not int or window_size < 2:
        raise ValueError('窗口大小必须是至少为 2 的整数')
    is_anomaly(0, threshold)  # 复用第一课的阈值校验
    if not all(math.isfinite(x) for x in values):
        raise ValueError('指标必须为有限数值')

    results = []
    for i, value in enumerate(values):
        row = dict(index=i, value=value, mean=None, std=None, score=None, status='预热')
        if i >= window_size:
            # 动态基线：最近 N 个历史值；固定基线：最初 N 个值。
            history = values[i-window_size:i] if dynamic else values[:window_size]
            mu, sigma = baseline(history)
            row.update(mean=mu, std=sigma, status='无法评分')
            if sigma > 0:
                score = zscore(value, mu, sigma)
                row.update(score=score, status='异常' if is_anomaly(score, threshold) else '正常')
        results.append(row)
    return results


def fmt(value):
    return '-' if value is None else f'{value:.2f}'


def main():
    parser = argparse.ArgumentParser(description='滑动窗口与动态基线实验')
    parser.add_argument('--window', type=int, default=5)
    parser.add_argument('--threshold', type=float, default=3)
    args = parser.parse_args()
    try:
        fixed = detect(CPU, args.window, args.threshold, dynamic=False)
        rolling = detect(CPU, args.window, args.threshold)
    except ValueError as exc:
        parser.error(str(exc))
    print(f'窗口={args.window}, 阈值={args.threshold:g}')
    print('采样 CPU% | 固定均值 Z-Score 状态 | 动态均值 Z-Score 状态')
    for f, r in zip(fixed, rolling):
        print(f"{r['index']+1:>2} {r['value']:>4} | {fmt(f['mean']):>7} {fmt(f['score']):>7} {f['status']} | {fmt(r['mean']):>7} {fmt(r['score']):>7} {r['status']}")
    print('固定异常数:', sum(r['status'] == '异常' for r in fixed))
    print('动态异常数:', sum(r['status'] == '异常' for r in rolling))


if __name__ == '__main__':
    main()
