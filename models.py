import json
from typing import Dict, List, Optional
from dataclasses import dataclass, field


@dataclass
class Node:
    """Вычислительный узел (edge или cloud)"""
    id: str
    type: str  # "edge" или "cloud"
    cpu_capacity: float
    cpu_available: float
    mem_capacity: float
    mem_available: float
    location: str
    queue: List['Task'] = field(default_factory=list)

    def can_accept(self, task: 'Task') -> bool:
        """Проверка, может ли узел принять задачу"""
        return (self.cpu_available >= task.cpu_demand and
                self.mem_available >= task.mem_demand)

    def allocate(self, task: 'Task'):
        """Выделить ресурсы под задачу"""
        self.cpu_available -= task.cpu_demand
        self.mem_available -= task.mem_demand
        self.queue.append(task)

    def release(self, task: 'Task'):
        """Освободить ресурсы после завершения задачи"""
        self.cpu_available += task.cpu_demand
        self.mem_available += task.mem_demand
        if task in self.queue:
            self.queue.remove(task)

    def get_queue_time(self) -> float:
        """Расчёт времени ожидания в очереди (мс)"""
        if not self.queue:
            return 0.0
        total_cpu = sum(t.cpu_demand for t in self.queue)
        return (total_cpu / self.cpu_capacity) * 1000  # нормировка в мс


@dataclass
class Link:
    """Сетевой канал между узлами"""
    source: str
    destination: str
    latency: float  # мс
    bandwidth: float  # Мбит/с

    def transmission_time(self, data_size_kb: float) -> float:
        """Время передачи данных (мс)"""
        # bandwidth в Мбит/с -> КБ/с: bandwidth * 125
        return self.latency + (data_size_kb / (self.bandwidth * 125)) * 1000


@dataclass
class TaskClass:
    """Шаблон класса задач"""
    app_type: str
    cpu_demand_range: List[float]  # [min, max]
    mem_demand: float
    data_in_size: float
    data_out_size: float
    deadline: float
    priority: int


@dataclass
class Task:
    """Экземпляр задачи"""
    task_id: int
    app_type: str
    arrival_time: float
    cpu_demand: float
    mem_demand: float
    data_in_size: float
    data_out_size: float
    deadline: float

    # Заполняются планировщиком
    assigned_node: Optional[str] = None
    start_time: Optional[float] = None
    completion_time: Optional[float] = None

    # Метрики
    network_latency: float = 0.0
    queue_latency: float = 0.0
    compute_latency: float = 0.0

    @property
    def total_latency(self) -> float:
        return self.network_latency + self.queue_latency + self.compute_latency

    @property
    def deadline_met(self) -> bool:
        if self.completion_time is None:
            return False
        return self.total_latency <= self.deadline


class Infrastructure:
    """Инфраструктура системы"""

    def __init__(self, nodes: List[Node], links: List[Link]):
        self.nodes: Dict[str, Node] = {n.id: n for n in nodes}
        self.links: Dict[tuple, Link] = {(l.source, l.destination): l for l in links}

    def get_link(self, source: str, dest: str) -> Optional[Link]:
        """Получить канал между узлами"""
        return self.links.get((source, dest))

    @classmethod
    def from_json(cls, filepath: str):
        """Загрузка из JSON"""
        with open(filepath, 'r') as f:
            data = json.load(f)
        nodes = [Node(**n) for n in data['nodes']]
        links = [Link(**l) for l in data['links']]
        return cls(nodes, links)


