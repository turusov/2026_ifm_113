import random
import json
from typing import List
from models import Task, TaskClass


class WorkloadGenerator:
    """Генератор синтетической нагрузки"""

    def __init__(self, task_classes: List[TaskClass], seed: int = 42):
        self.task_classes = {tc.app_type: tc for tc in task_classes}
        random.seed(seed)

    def generate_poisson_workload(
            self,
            duration: float,  # длительность симуляции (сек)
            arrival_rate: float,  # задач в секунду (λ)
            app_mix: dict  # {"VideoAnalytics": 0.3, "IoTTelemetry": 0.7}
    ) -> List[Task]:
        """
        Генерация потока задач с пуассоновским распределением прибытия

        Args:
            duration: время симуляции в секундах
            arrival_rate: интенсивность потока (задач/сек)
            app_mix: доли типов приложений (сумма = 1.0)
        """
        tasks = []
        task_id = 0
        current_time = 0.0

        while current_time < duration:
            # Межприбытийный интервал (экспоненциальное распределение)
            inter_arrival = random.expovariate(arrival_rate)
            current_time += inter_arrival

            if current_time >= duration:
                break

            # Выбор типа приложения согласно app_mix
            app_type = random.choices(
                list(app_mix.keys()),
                weights=list(app_mix.values())
            )[0]

            task_class = self.task_classes[app_type]

            # Генерация параметров задачи
            cpu_demand = random.uniform(*task_class.cpu_demand_range)

            task = Task(
                task_id=task_id,
                app_type=app_type,
                arrival_time=current_time,
                cpu_demand=cpu_demand,
                mem_demand=task_class.mem_demand,
                data_in_size=task_class.data_in_size,
                data_out_size=task_class.data_out_size,
                deadline=task_class.deadline
            )

            tasks.append(task)
            task_id += 1

        return tasks

    def generate_workload_profiles(self) -> dict:
        """
        Создание стандартных профилей нагрузки

        Returns:
            dict с профилями "low", "medium", "high"
        """
        profiles = {
            "low": {
                "duration": 60.0,  # 1 минута
                "arrival_rate": 10,  # 10 задач/сек
                "app_mix": {"VideoAnalytics": 0.2, "IoTTelemetry": 0.8}
            },
            "medium": {
                "duration": 60.0,
                "arrival_rate": 50,  # 50 задач/сек
                "app_mix": {"VideoAnalytics": 0.4, "IoTTelemetry": 0.6}
            },
            "high": {
                "duration": 60.0,
                "arrival_rate": 100,  # 100 задач/сек
                "app_mix": {"VideoAnalytics": 0.5, "IoTTelemetry": 0.5}
            }
        }

        workloads = {}
        for profile_name, params in profiles.items():
            workloads[profile_name] = self.generate_poisson_workload(**params)

        return workloads

    @classmethod
    def from_json(cls, filepath: str, seed: int = 42):
        """Загрузка классов задач из JSON"""
        with open(filepath, 'r') as f:
            data = json.load(f)
        task_classes = [TaskClass(**tc) for tc in data['task_classes']]
        return cls(task_classes, seed)
