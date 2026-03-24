from .celery_app import celery_app
from .word_task import process_word_file

__all__ = ['celery_app', 'process_word_file']