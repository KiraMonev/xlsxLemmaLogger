import traceback
from app.db.database import SessionLocal
from app.repositories.task_repository import TaskRepository
from app.services.nlp import extract_words, get_lemma
from app.services.export import export_to_excel

def process_file_task(task_id: str, file_path: str, result_path: str):
    """
    Основная логика анализа файла.
    """
    db = SessionLocal()
    task_repo = TaskRepository(db)
    
    try:
        task = task_repo.get(task_id)
        if not task:
            return
            
        task_repo.update(task, status="processing")

        word_stats = {}
        total_lines = 0

        with open(file_path, 'r', encoding='utf-8') as f:
            for line_idx, line in enumerate(f):
                total_lines += 1
                words = extract_words(line)
                for word in words:
                    lemma = get_lemma(word)
                    if lemma not in word_stats:
                        word_stats[lemma] = {"total": 0, "lines": {}}
                    
                    word_stats[lemma]["total"] += 1
                    
                    if line_idx not in word_stats[lemma]["lines"]:
                        word_stats[lemma]["lines"][line_idx] = 0
                    word_stats[lemma]["lines"][line_idx] += 1
                    
        export_to_excel(word_stats, total_lines, result_path)
        
        task_repo.update(task, status="completed", result_path=result_path)
        
    except Exception as e:
        task = task_repo.get(task_id)
        if task:
            error_msg = str(e) + "\n" + traceback.format_exc()
            task_repo.update(task, status="error", error=error_msg)
    finally:
        db.close()
