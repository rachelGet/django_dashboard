from __future__ import absolute_import, unicode_literals
import os
from celery import Celery
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
app = Celery('backoffice-cv')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks(lambda: settings.INSTALLED_APPS)

@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')

app.conf.update(
    broker_url='redis://localhost:6380/0',
    result_backend='redis://localhost:6380/0',
    broker_connection_retry=True,
    broker_connection_retry_on_startup=True,
)

app.conf.worker_pool = 'eventlet'
