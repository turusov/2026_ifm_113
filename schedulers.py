from abc import ABC, abstractmethod
from typing import List
import random
from models import Task, Node, Infrastructure


class Scheduler(ABC):
    """Базовый класс планировщика"""

    def __init__(self, infrastructure: Infrastructure):
        self.infra = infrastructure

    @abstractmethod
    def schedule(self, task: Task) -> str:
        """Выбрать узел для задачи. Возвращает node_id"""
        pass

    def calculate_latency(self, task: Task, node_id: str) -> dict:
        """Рассчитать компоненты задержки для задачи на узле"""
        node = self.infra.nodes[node_id]
        link = self.infra.get_link("gateway", node_id)

        # 1. Сетевая задержка
        if link:
            net_lat = link.transmission_time(task.data_in_size)
        else:
            net_lat = 0.0

        # 2. Задержка в очереди
        queue_lat = node.get_queue_time()

        # 3. Время вычисления
        compute_lat = (task.cpu_demand / node.cpu_capacity) * 1000

        return {
            'network': net_lat,
            'queue': queue_lat,
            'compute': compute_lat,
            'total': net_lat + queue_lat + compute_lat
        }


class RandomScheduler(Scheduler):
    """Baseline: случайный выбор узла"""

    def schedule(self, task: Task) -> str:
        available = [n.id for n in self.infra.nodes.values()
                     if n.can_accept(task)]
        if not available:
            return "cloud"  # fallback
        return random.choice(available)


class RoundRobinScheduler(Scheduler):
    """Baseline: Round-robin по узлам"""

    def __init__(self, infrastructure: Infrastructure):
        super().__init__(infrastructure)
        self.current_idx = 0
        self.node_list = list(infrastructure.nodes.keys())

    def schedule(self, task: Task) -> str:
        for _ in range(len(self.node_list)):
            node_id = self.node_list[self.current_idx]
            self.current_idx = (self.current_idx + 1) % len(self.node_list)
            if self.infra.nodes[node_id].can_accept(task):
                return node_id
        return "cloud"


class NearestEdgeScheduler(Scheduler):
    """Baseline: всегда ближайший edge (минимальная задержка линии)"""

    def schedule(self, task: Task) -> str:
        edge_nodes = [(n.id, self.infra.get_link("gateway", n.id))
                      for n in self.infra.nodes.values() if n.type == "edge"]

        # Сортируем по задержке канала
        edge_nodes = [(nid, link) for nid, link in edge_nodes if link is not None]
        edge_nodes.sort(key=lambda x: x[1].latency)

        for node_id, _ in edge_nodes:
            if self.infra.nodes[node_id].can_accept(task):
                return node_id

        return "cloud"


class QoSAwareScheduler(Scheduler):
    """
    Твой основной алгоритм: QoS-ориентированный планировщик

    Логика:
    1. Фильтруем узлы, которые могут уложиться в дедлайн
    2. Среди них выбираем узел с минимальной загрузкой (или минимальной задержкой)
    """

    def schedule(self, task: Task) -> str:
        candidates = []

        for node_id, node in self.infra.nodes.items():
            if not node.can_accept(task):
                continue

            latency = self.calculate_latency(task, node_id)

            # Проверка дедлайна
            if latency['total'] <= task.deadline:
                candidates.append({
                    'node_id': node_id,
                    'latency': latency['total'],
                    'utilization': 1 - (node.cpu_available / node.cpu_capacity)
                })

        if not candidates:
            # Если никто не укладывается — выбираем с минимальной задержкой
            all_nodes = []
            for node_id in self.infra.nodes.keys():
                if self.infra.nodes[node_id].can_accept(task):
                    lat = self.calculate_latency(task, node_id)
                    all_nodes.append({'node_id': node_id, 'latency': lat['total']})

            if all_nodes:
                return min(all_nodes, key=lambda x: x['latency'])['node_id']
            return "cloud"

        # Среди кандидатов выбираем узел с минимальной утилизацией (балансировка)
        best = min(candidates, key=lambda x: x['utilization'])
        return best['node_id']
