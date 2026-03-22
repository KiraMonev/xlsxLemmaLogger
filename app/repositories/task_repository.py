from sqlalchemy.orm import Session
from app.db.models import Task

class TaskRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, task_id: str) -> Task | None:
        """Получить задачу по ID"""
        return self.db.query(Task).filter(Task.id == task_id).first()

    def create(self) -> Task:
        """Создать новую пустую задачу"""
        task = Task()
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        return task

    def update(self, task: Task, **kwargs) -> Task:
        """Обновить поля задачи"""
        for key, value in kwargs.items():
            setattr(task, key, value)
        self.db.commit()
        self.db.refresh(task)
        return task
