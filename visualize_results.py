import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Настройка для корректного отображения кириллицы
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['axes.unicode_minus'] = False


def plot_deadline_miss_rate(df, output_path='results/dmr_comparison.png'):
    """График: Deadline Miss Rate по профилям нагрузки"""
    pivot = df.pivot(index='workload_profile',
                     columns='scheduler',
                     values='deadline_miss_rate')

    # Порядок профилей и алгоритмов
    profile_order = ['low', 'medium', 'high']
    pivot = pivot.reindex(profile_order)

    fig, ax = plt.subplots(figsize=(10, 6))
    x = np.arange(len(profile_order))
    width = 0.2

    colors = {'Random': '#e74c3c', 'RoundRobin': '#f39c12',
              'NearestEdge': '#3498db', 'QoSAware': '#2ecc71'}

    for i, scheduler in enumerate(['Random', 'RoundRobin', 'NearestEdge', 'QoSAware']):
        values = pivot[scheduler].values
        ax.bar(x + i * width, values, width, label=scheduler, color=colors[scheduler])

    ax.set_xlabel('Workload Profile', fontsize=12, fontweight='bold')
    ax.set_ylabel('Deadline Miss Rate (%)', fontsize=12, fontweight='bold')
    ax.set_title('Deadline Miss Rate Comparison', fontsize=14, fontweight='bold')
    ax.set_xticks(x + width * 1.5)
    ax.set_xticklabels(profile_order)
    ax.legend(loc='upper left')
    ax.grid(axis='y', alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"Сохранён график: {output_path}")
    plt.close()


def plot_avg_latency(df, output_path='results/latency_comparison.png'):
    """График: Средняя задержка по профилям"""
    pivot = df.pivot(index='workload_profile',
                     columns='scheduler',
                     values='avg_latency')

    profile_order = ['low', 'medium', 'high']
    pivot = pivot.reindex(profile_order)

    fig, ax = plt.subplots(figsize=(10, 6))

    for scheduler in ['Random', 'RoundRobin', 'NearestEdge', 'QoSAware']:
        ax.plot(profile_order, pivot[scheduler], marker='o',
                linewidth=2, markersize=8, label=scheduler)

    ax.set_xlabel('Workload Profile', fontsize=12, fontweight='bold')
    ax.set_ylabel('Average Latency (ms)', fontsize=12, fontweight='bold')
    ax.set_title('Average Latency Comparison', fontsize=14, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"Сохранён график: {output_path}")
    plt.close()


def plot_p95_latency(df, output_path='results/p95_latency_comparison.png'):
    """График: 95-й перцентиль задержки"""
    pivot = df.pivot(index='workload_profile',
                     columns='scheduler',
                     values='p95_latency')

    profile_order = ['low', 'medium', 'high']
    pivot = pivot.reindex(profile_order)

    fig, ax = plt.subplots(figsize=(10, 6))
    x = np.arange(len(profile_order))
    width = 0.2

    colors = {'Random': '#e74c3c', 'RoundRobin': '#f39c12',
              'NearestEdge': '#3498db', 'QoSAware': '#2ecc71'}

    for i, scheduler in enumerate(['Random', 'RoundRobin', 'NearestEdge', 'QoSAware']):
        values = pivot[scheduler].values
        ax.bar(x + i * width, values, width, label=scheduler, color=colors[scheduler])

    ax.set_xlabel('Workload Profile', fontsize=12, fontweight='bold')
    ax.set_ylabel('P95 Latency (ms)', fontsize=12, fontweight='bold')
    ax.set_title('95th Percentile Latency Comparison', fontsize=14, fontweight='bold')
    ax.set_xticks(x + width * 1.5)
    ax.set_xticklabels(profile_order)
    ax.legend()
    ax.grid(axis='y', alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"Сохранён график: {output_path}")
    plt.close()


def plot_throughput(df, output_path='results/throughput_comparison.png'):
    """График: Пропускная способность"""
    pivot = df.pivot(index='workload_profile',
                     columns='scheduler',
                     values='throughput')

    profile_order = ['low', 'medium', 'high']
    pivot = pivot.reindex(profile_order)

    fig, ax = plt.subplots(figsize=(10, 6))

    for scheduler in ['Random', 'RoundRobin', 'NearestEdge', 'QoSAware']:
        ax.plot(profile_order, pivot[scheduler], marker='s',
                linewidth=2, markersize=8, label=scheduler)

    ax.set_xlabel('Workload Profile', fontsize=12, fontweight='bold')
    ax.set_ylabel('Throughput (tasks/sec)', fontsize=12, fontweight='bold')
    ax.set_title('System Throughput Comparison', fontsize=14, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"Сохранён график: {output_path}")
    plt.close()


def plot_utilization(df, output_path='results/utilization_comparison.png'):
    """График: Утилизация узлов"""
    pivot = df.pivot(index='workload_profile',
                     columns='scheduler',
                     values='avg_node_utilization')

    profile_order = ['low', 'medium', 'high']
    pivot = pivot.reindex(profile_order)

    fig, ax = plt.subplots(figsize=(10, 6))

    for scheduler in ['Random', 'RoundRobin', 'NearestEdge', 'QoSAware']:
        ax.plot(profile_order, pivot[scheduler], marker='^',
                linewidth=2, markersize=8, label=scheduler)

    ax.set_xlabel('Workload Profile', fontsize=12, fontweight='bold')
    ax.set_ylabel('Average Node Utilization (%)', fontsize=12, fontweight='bold')
    ax.set_title('Resource Utilization Comparison', fontsize=14, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"Сохранён график: {output_path}")
    plt.close()


def generate_summary_table(df, output_path='results/summary_table.csv'):
    """Генерация сводной таблицы для статьи"""
    summary = df.groupby('scheduler').agg({
        'deadline_miss_rate': 'mean',
        'avg_latency': 'mean',
        'p95_latency': 'mean',
        'throughput': 'mean',
        'avg_node_utilization': 'mean'
    }).round(2)

    summary.to_csv(output_path)
    print(f"\nСохранена сводная таблица: {output_path}")
    print(summary)

    return summary


def main():
    # Загрузка результатов
    df = pd.read_csv('results/experiment_results.csv')

    print("=== Построение графиков ===\n")

    # Построение всех графиков
    plot_deadline_miss_rate(df)
    plot_avg_latency(df)
    plot_p95_latency(df)
    plot_throughput(df)
    plot_utilization(df)

    # Сводная таблица
    summary = generate_summary_table(df)

    # Расчёт улучшений QoSAware относительно baseline
    print("\n=== Улучшения QoSAware относительно baseline ===")
    qos_metrics = (df[df['scheduler'] == 'QoSAware']
               .groupby('workload_profile')
               .mean(numeric_only=True))
    random_metrics = (df[df['scheduler'] == 'Random']
                  .groupby('workload_profile')
                  .mean(numeric_only=True))

    improvement_dmr = ((random_metrics['deadline_miss_rate'] -
                        qos_metrics['deadline_miss_rate']) /
                       random_metrics['deadline_miss_rate'] * 100)

    print("\nСнижение DMR (%) относительно Random:")
    for profile in ['low', 'medium', 'high']:
        print(f"  {profile}: {improvement_dmr[profile]:.1f}%")


if __name__ == '__main__':
    main()
