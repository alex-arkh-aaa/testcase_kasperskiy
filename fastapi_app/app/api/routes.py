from datetime import datetime
import uuid
import os
import redis
from fastapi import APIRouter, UploadFile, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from app.config import Config
from app.tasks.word_task import process_word_file

router = APIRouter()

redis_client = redis.Redis.from_url(Config.REDIS_URL)

os.makedirs(Config.TEMP_DIR, exist_ok=True)
os.makedirs(Config.RESULTS_DIR, exist_ok=True)

@router.post("/public/report/export")
async def export_report(file: UploadFile):
    # Проверка размера
    file.file.seek(0, 2)
    file_size = file.file.tell()
    file.file.seek(0)
    if file_size > Config.MAX_FILE_SIZE:
        raise HTTPException(413, f"File too large. Max {Config.MAX_FILE_SIZE // (1024*1024)} MB")

    task_id = str(uuid.uuid4())
    file_path = os.path.join(Config.TEMP_DIR, f"{task_id}.txt")

    # Сохраняем файл
    with open(file_path, "wb") as f:
        while chunk := await file.read(8192):
            f.write(chunk)

    # Сохраняем метаданные в Redis
    redis_client.hset(f"task:{task_id}", mapping={
        "status": "pending",
        "file_path": file_path,
        "created_at": str(datetime.now())
    })
    redis_client.expire(f"task:{task_id}", 86400)  # 24 часа

    # Ставим в очередь Celery
    process_word_file.delay(file_path, task_id)

    return {"task_id": task_id, "status": "pending"}

@router.get("/public/report/export/{task_id}")
async def get_report(task_id: str):
    data = redis_client.hgetall(f"task:{task_id}")
    if not data:
        raise HTTPException(404, "Task not found")

    status = data.get(b"status", b"").decode()
    if status == "completed":
        result_path = data.get(b"result_path", b"").decode()
        return FileResponse(result_path, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            filename=f"report_{task_id}.xlsx")
    elif status == "failed":
        error = data.get(b"error", b"").decode()
        raise HTTPException(500, f"Processing failed: {error}")
    else:
        return {"task_id": task_id, "status": status, "message": "Processing in progress, please try again later"}