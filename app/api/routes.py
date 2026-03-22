import os
import shutil
import asyncio
from concurrent.futures import ProcessPoolExecutor
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.repositories.task_repository import TaskRepository
from app.schemas.task import TaskResponse, TaskStatusResponse
from app.services.worker import process_file_task
from app.core.config import UPLOADS_DIR, REPORTS_DIR

router = APIRouter()
process_pool = ProcessPoolExecutor(max_workers=4)

def get_task_repository(db: Session = Depends(get_db)) -> TaskRepository:
    return TaskRepository(db)

def run_worker_task(task_id: str, file_path: str, result_path: str):
    """Запуск CPU-bound задачи в пуле процессов"""
    process_pool.submit(process_file_task, task_id, file_path, result_path)

@router.post("/export", response_model=TaskResponse, status_code=202)
def export_report(
    background_tasks: BackgroundTasks, 
    file: UploadFile = File(...), 
    task_repo: TaskRepository = Depends(get_task_repository)
):
    """Обработка загрузки файла и создание задачи"""
    if not file.filename:
        raise HTTPException(status_code=400, detail="Не передан файл")

    task = task_repo.create()

    file_ext = os.path.splitext(file.filename)[1]
    input_file_path = os.path.join(UPLOADS_DIR, f"{task.id}{file_ext}")
    result_file_path = os.path.join(REPORTS_DIR, f"{task.id}.xlsx")
    
    try:
        with open(input_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        task_repo.update(task, status="error", error=f"Ошибка сохранения файла: {str(e)}")
        raise HTTPException(status_code=500, detail="Ошибка при загрузке файла")
    finally:
        file.file.close()

    task_repo.update(task, file_path=input_file_path)

    background_tasks.add_task(run_worker_task, task.id, input_file_path, result_file_path)

    return TaskResponse(
        task_id=task.id,
        status=task.status,
        message="Файл принят в обработку. Опрашивайте статус через /public/report/status/{task_id}"
    )

@router.get("/status/{task_id}", response_model=TaskStatusResponse)
def get_task_status(task_id: str, task_repo: TaskRepository = Depends(get_task_repository)):
    """Получение статуса задачи"""
    task = task_repo.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return task

@router.get("/download/{task_id}")
def download_report(task_id: str, task_repo: TaskRepository = Depends(get_task_repository)):
    """Скачивание сформированного XLSX отчета"""
    task = task_repo.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    if task.status != "completed" or not task.result_path:
        raise HTTPException(status_code=400, detail=f"Отчет еще не готов. Текущий статус: {task.status}")
    if not os.path.exists(task.result_path):
        raise HTTPException(status_code=500, detail="Файл результата не найден на сервере")
        
    return FileResponse(
        path=task.result_path,
        filename=f"report_{task_id}.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
