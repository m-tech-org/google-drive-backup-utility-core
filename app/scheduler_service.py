#!/usr/bin/env python3
# scheduler_service.py

import logging
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

from .config_service import cfg

logger = logging.getLogger(__name__)


class SchedulerService:
    def __init__(self, blocking: bool = True):
        # Blocking for the headless daemon; background for the UI, which
        # needs the Tk mainloop to keep the foreground.
        self.scheduler = BlockingScheduler() if blocking else BackgroundScheduler()
        logger.info("Scheduler Service Initialized")

    def setup_scheduler(self, job):
        schedule_type = cfg.scheduler_type

        if schedule_type == 'cron':
            cron_string = cfg.scheduler_cron
            fields = cron_string.split()

            trigger = CronTrigger(
                second=fields[0],
                minute=fields[1],
                hour=fields[2],
                day=fields[3],
                month=fields[4],
                day_of_week=fields[5],
                year=fields[6] if len(fields) > 6 else '*'
            )
            self.scheduler.add_job(job, trigger)
            logger.info(f"Scheduled: Type '{schedule_type}'. Cron pattern '{cron_string}' for job '{job.__name__}'")

        elif schedule_type == 'daily':
            schedule_time = cfg.scheduler_time
            hour, minute = schedule_time.split(':')
            self.scheduler.add_job(job, 'cron', hour=hour, minute=minute)
            logger.info(f"Scheduled: Type '{schedule_type}'. Time at {schedule_time} for job '{job.__name__}'")

        else:
            logger.error(f"Unsupported schedule type: {schedule_type}")
            return

    def start(self):
        try:
            self.scheduler.start()

        except (KeyboardInterrupt, SystemExit):
            logger.info("Scheduler stopped by user.")

    def stop(self):
        if self.scheduler.running:
            self.scheduler.shutdown(wait=False)
            logger.info("Scheduler stopped.")


def start_scheduler(job_fn):
    """`job_fn` is injected by the caller — the core edition passes its own
    `start_jobs`, the Pro edition passes its own (DB backup/retention/
    notifications included) — so this module never has to know which
    edition is running it."""
    sch = SchedulerService()
    sch.setup_scheduler(job_fn)
    sch.start()
