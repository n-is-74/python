"""
Модуль для управления задачами
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Any, Optional


class TaskManager:
    """Класс для управления задачами"""
    
    def __init__(self, filename: str = "tasks.json"):
        self.filename = filename
        self.tasks = self._load_tasks()
    
    def _load_tasks(self) -> List[Dict[str, Any]]:
        """Загружает задачи из файла"""
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                return []
        return []
    
    def _save_tasks(self) -> None:
        """Сохраняет задачи в файл"""
        with open(self.filename, 'w', encoding='utf-8') as f:
            json.dump(self.tasks, f, ensure_ascii=False, indent=2)
    
    def add_task(self, title: str, description: str = "") -> int:
        """Добавляет новую задачу"""
        task_id = max([task.get('id', 0) for task in self.tasks], default=0) + 1
        
        new_task = {
            'id': task_id,
            'title': title,
            'description': description,
            'completed': False,
            'created_at': datetime.now().isoformat(),
            'completed_at': None
        }
        
        self.tasks.append(new_task)
        self._save_tasks()
        return task_id
    
    def complete_task(self, task_id: int) -> bool:
        """Отмечает задачу как выполненную"""
        for task in self.tasks:
            if task['id'] == task_id:
                task['completed'] = True
                task['completed_at'] = datetime.now().isoformat()
                self._save_tasks()
                return True
        return False
    
    def delete_task(self, task_id: int) -> bool:
        """Удаляет задачу"""
        initial_length = len(self.tasks)
        self.tasks = [task for task in self.tasks if task['id'] != task_id]
        
        if len(self.tasks) < initial_length:
            self._save_tasks()
            return True
        return False
    
    def get_tasks(self, show_completed: bool = True) -> List[Dict[str, Any]]:
        """Получает список задач"""
        if show_completed:
            return self.tasks
        return [task for task in self.tasks if not task['completed']]
    
    def get_task(self, task_id: int) -> Optional[Dict[str, Any]]:
        """Получает конкретную задачу по ID"""
        for task in self.tasks:
            if task['id'] == task_id:
                return task
        return None