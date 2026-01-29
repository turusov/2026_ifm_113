import numpy as np
from typing import List, Dict
from models import Task, Infrastructure
from schedulers import Scheduler


class EdgeSimulator:
    """Дискретно-событийный симулятор edge-системы"""

    def __init__(self, infrastructure: Infrastructure, scheduler: Scheduler):
        self.infra = infrastructure
        self.scheduler = scheduler
        self.current_time = 0.0
        self.completed_tasks: List[Task] = []
        self.active_tasks: List[Task] = []

    def run(self, workload: List[Task]) -> Dict:
        """
        Запуск симуляции

        Args:
            workload: список задач с временами прибытия

        Returns:
            dict с метриками эксперимента
        """
        # Сортируем задачи по времени прибытия
        workload = sorted(workload, key=lambda t: t.arrival_time)

        for task in workload:
            self.current_time = task.arrival_time

            # Планирование задачи
            node_id = self.scheduler.schedule(task)
            task.assigned_node = node_id

            # Расчёт компонентов задержки
            latency = self.scheduler.calculate_latency(task, node_id)
            task.network_latency = latency['network']
            task.queue_latency = latency['queue']
            task.compute_latency = latency['compute']

            # Время начала и завершения
            task.start_time = self.current_time
            task.completion_time = self.current_time + task.total_latency

            # Выделение ресурсов
            node = self.infra.nodes[node_id]
            if node.can_accept(task):
                node.allocate(task)
                self.active_tasks.append(task)
            else:
                # Если ресурсов нет — задача отклонена (упрощение)
                task.completion_time = None

            # Освобождение завершённых задач (упрощённая модель)
            self._release_completed_tasks()

        # Финализация всех активных задач
        for task in self.active_tasks:
            if task.assigned_node:
                self.infra.nodes[task.assigned_node].release(task)
            self.completed_tasks.append(task)

        self.active_tasks = []

        # Расчёт метрик
        metrics = self._calculate_metrics()
        return metrics

    def _release_completed_tasks(self):
        """Освобождение задач, которые завершились к текущему времени"""
        still_active = []
        for task in self.active_tasks:
            if task.completion_time and task.completion_time <= self.current_time:
                # Задача завершена
                node = self.infra.nodes[task.assigned_node]
                node.release(task)
                self.completed_tasks.append(task)
            else:
                still_active.append(task)
        self.active_tasks = still_active

    def _calculate_metrics(self) -> Dict:
        """Расчёт всех метрик эксперимента"""
        tasks = [t for t in self.completed_tasks if t.completion_time is not None]

        if not tasks:
            return {
                'total_tasks': 0,
                'completed_tasks': 0,
                'deadline_miss_rate': 100.0,
                'avg_latency': 0.0,
                'p95_latency': 0.0,
                'throughput': 0.0,
                'avg_node_utilization': 0.0
            }

        # 1. Deadline Miss Rate
        missed = sum(1 for t in tasks if not t.deadline_met)
        dmr = (missed / len(tasks)) * 100

        # 2. Средняя задержка
        latencies = [t.total_latency for t in tasks]
        avg_lat = np.mean(latencies)

        # 3. 95-й перцентиль
        p95_lat = np.percentile(latencies, 95)

        # 4. Throughput (задач/сек)
        duration = max(t.completion_time for t in tasks)
        throughput = len(tasks) / duration if duration > 0 else 0

        # 5. Средняя утилизация узлов
        utilizations = []
        for node in self.infra.nodes.values():
            util = 1 - (node.cpu_available / node.cpu_capacity)
            utilizations.append(util * 100)
        avg_util = np.mean(utilizations)

        return {
            'total_tasks': len(self.completed_tasks),
            'completed_tasks': len(tasks),
            'deadline_miss_rate': dmr,
            'avg_latency': avg_lat,
            'p95_latency': p95_lat,
            'throughput': throughput,
            'avg_node_utilization': avg_util,
            'latency_by_app': self._latency_by_app_type(tasks),
            'dmr_by_app': self._dmr_by_app_type(tasks)
        }

    def _latency_by_app_type(self, tasks: List[Task]) -> Dict[str, float]:
        """Средняя задержка по типам приложений"""
        by_app = {}
        for task in tasks:
            if task.app_type not in by_app:
                by_app[task.app_type] = []
            by_app[task.app_type].append(task.total_latency)
        return {app: np.mean(lats) for app, lats in by_app.items()}

    def _dmr_by_app_type(self, tasks: List[Task]) -> Dict[str, float]:
        """DMR по типам приложений"""
        by_app = {}
        for task in tasks:
            if task.app_type not in by_app:
                by_app[task.app_type] = {'total': 0, 'missed': 0}
            by_app[task.app_type]['total'] += 1
            if not task.deadline_met:
                by_app[task.app_type]['missed'] += 1

        return {app: (stats['missed'] / stats['total']) * 100
                for app, stats in by_app.items()}

    def reset(self):
        """Сброс состояния для нового эксперимента"""
        self.current_time = 0.0
        self.completed_tasks = []
        self.active_tasks = []

        # Сброс состояния узлов
        for node in self.infra.nodes.values():
            node.cpu_available = node.cpu_capacity
            node.mem_available = node.mem_capacity
            node.queue = []
