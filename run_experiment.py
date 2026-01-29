import json
import pandas as pd
from models import Infrastructure
from schedulers import (RandomScheduler, RoundRobinScheduler,
                        NearestEdgeScheduler, QoSAwareScheduler)
from workload_gen import WorkloadGenerator
from simulator import EdgeSimulator


def run_single_experiment(infra, scheduler, workload, scheduler_name):
    """Запуск одного эксперимента"""
    sim = EdgeSimulator(infra, scheduler)
    metrics = sim.run(workload)
    metrics['scheduler'] = scheduler_name
    sim.reset()
    return metrics


def main():
    # Загрузка конфигурации
    infra = Infrastructure.from_json('config/nodes.json')
    workload_gen = WorkloadGenerator.from_json('config/task_classes.json', seed=42)

    # Генерация профилей нагрузки
    workloads = workload_gen.generate_workload_profiles()

    # Определение алгоритмов
    schedulers = {
        'Random': RandomScheduler(infra),
        'RoundRobin': RoundRobinScheduler(infra),
        'NearestEdge': NearestEdgeScheduler(infra),
        'QoSAware': QoSAwareScheduler(infra)
    }

    # Запуск экспериментов
    results = []

    for profile_name, workload in workloads.items():
        print(f"\n=== Профиль нагрузки: {profile_name} ===")
        print(f"Всего задач: {len(workload)}")

        for sched_name, scheduler in schedulers.items():
            print(f"  Запуск {sched_name}...", end=' ')
            metrics = run_single_experiment(infra, scheduler, workload, sched_name)
            metrics['workload_profile'] = profile_name
            results.append(metrics)
            print(f"DMR: {metrics['deadline_miss_rate']:.2f}%")

            # Сброс инфраструктуры между экспериментами
            infra = Infrastructure.from_json('config/nodes.json')
            schedulers[sched_name] = type(scheduler)(infra)

    # Сохранение результатов
    df = pd.DataFrame(results)
    df.to_csv('results/experiment_results.csv', index=False)

    # ... после df.to_csv('results/experiment_results.csv', index=False)

    # Построение графиков
    print("\n=== Генерация графиков ===")
    import visualize_results
    visualize_results.main()

    # Вывод сводной таблицы
    print("\n=== Сводная таблица результатов ===")
    summary = df.pivot_table(
        index='scheduler',
        columns='workload_profile',
        values=['deadline_miss_rate', 'avg_latency', 'throughput']
    )
    print(summary)

    # Детальная таблица по метрикам
    print("\n=== Детальные метрики ===")
    print(df[['scheduler', 'workload_profile', 'deadline_miss_rate',
              'avg_latency', 'p95_latency', 'throughput', 'avg_node_utilization']])


if __name__ == '__main__':
    main()
