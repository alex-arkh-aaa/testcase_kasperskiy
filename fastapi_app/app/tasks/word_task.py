import os
import redis
from datetime import datetime
from app.tasks.celery_app import celery_app
from app.config import Config

redis_client = redis.Redis.from_url(Config.REDIS_URL)

@celery_app.task(name="process_word_file")
def process_word_file(file_path: str, task_id: str):
    print(f"=== TASK STARTED ===")
    print(f"File: {file_path}")
    print(f"Task ID: {task_id}")
    
    try:
        # Обновляем статус
        redis_client.hset(f"task:{task_id}", "status", "processing")
        redis_client.hset(f"task:{task_id}", "started_at", str(datetime.now()))

        # Импортируем здесь
        from app.services.word_statistics import WordStatisticsCollector
        
        # Собираем статистику
        collector = WordStatisticsCollector()
        collector.process_file(file_path)

        # Экспортируем в Excel
        result_path = os.path.join(Config.RESULTS_DIR, f"{task_id}.xlsx")
        collector.export_to_excel(result_path)

        # Обновляем статус
        redis_client.hset(f"task:{task_id}", "status", "completed")
        redis_client.hset(f"task:{task_id}", "result_path", result_path)
        redis_client.hset(f"task:{task_id}", "completed_at", str(datetime.now()))

        # Удаляем исходный файл
        if os.path.exists(file_path):
            os.unlink(file_path)

        print("=== TASK COMPLETED ===")
        return {"status": "completed", "result_path": result_path}

    except Exception as e:
        print(f"=== TASK FAILED: {e} ===")
        import traceback
        traceback.print_exc()
        redis_client.hset(f"task:{task_id}", "status", "failed")
        redis_client.hset(f"task:{task_id}", "error", str(e))
        if os.path.exists(file_path):
            os.unlink(file_path)
        raise e