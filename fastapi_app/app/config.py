import os
import tempfile

class Config:
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    TEMP_DIR = os.path.join(tempfile.gettempdir(), "word_stats_uploads")
    RESULTS_DIR = os.path.join(tempfile.gettempdir(), "word_stats_results")
    MAX_FILE_SIZE = 500 * 1024 * 1024
    TASK_TIMEOUT = 3600