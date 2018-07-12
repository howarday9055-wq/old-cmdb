from __future__ import absolute_import, unicode_literals
import os
from celery import Celery

# 设置环境变量
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "giant_autoops.settings")

# 实例化Celery
app = Celery("giant_autoops")

# 使用django的settings文件配置celery
app.config_from_object("django.conf:settings", namespace="CELERY")

# Celery加载所有注册的应用
app.autodiscover_tasks()

@app.task(bind=True)
def debug_task(self):
    print("Request: {0!r}".format(self.request))
