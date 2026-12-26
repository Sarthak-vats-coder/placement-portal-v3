from celery import Celery, Task
from celery.schedules import crontab
from config import Config
from app import app   

class FlaskTask(Task):
    def __call__(self, *args, **kwargs):
        with app.app_context():
            return self.run(*args, **kwargs)

celery = Celery(
    "placement_portal",
    broker=Config.CELERY_BROKER_URL,
    backend=Config.CELERY_RESULT_BACKEND,
    include=["tasks"],   
)

celery.Task = FlaskTask

celery.conf.update(
    timezone="Asia/Kolkata",
    enable_utc=False,
    broker_connection_retry_on_startup=True,
    broker_connection_timeout=3,
    broker_transport_options={'socket_connect_timeout': 2, 'socket_timeout': 3},
    result_expires=3600,
)
celery.conf.beat_schedule = {
    
    "daily-interview-reminder": {
        "task": "tasks.daily_interview_reminder",
        "schedule": crontab(hour=17, minute=3),
    },
    "monthly-report-task": {
        "task": "tasks.monthly_report_task",
        "schedule": crontab(hour=17, minute=3, day_of_month=1),
    },

}
if Config.DEMO_ONLY:
    celery.conf.beat_schedule = {}
