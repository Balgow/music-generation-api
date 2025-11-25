from apscheduler.schedulers.asyncio import AsyncIOScheduler
from .sonic_tasks import (
    process_sonic_tasks, check_sonic_status
)
from .delivery import send_task

def start_scheduler() -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler(timezone='UTC')

    scheduler.add_job(process_sonic_tasks, 'interval', seconds=3, max_instances=1)
    scheduler.add_job(check_sonic_status, 'interval', seconds=3, max_instances=1)
    scheduler.add_job(send_task, 'interval', seconds=2, max_instances=1)

    scheduler.start()
