# -*- coding: utf-8 -*-
# Gunicorn configuration file
# 参数具体含义见 https://github.com/benoitc/gunicorn/blob/master/examples/example_config.py
import os
import multiprocessing

bind = "unix:/var/run/giant_autoops.sock"
backlog = 2048
chdir = "/home/frank/project/giant_autoops/giant_autoops"

workers = multiprocessing.cpu_count() * 2 + 1
#worker_class = "sync"
worker_class = "tornado"
#worker_class = "eventlet"
#worker_class = "gevent"
worker_connections = 1000
timeout = 120
keepalive = 30

daemon = True
pidfile = "/home/frank/project/giant_autoops/gunicorn.pid"
user = "root"
group = "root"

loglevel = 'info'
access_log_format = '%(t)s %(p)s %(h)s "%(r)s" %(s)s %(L)s %(b)s %(f)s" "%(a)s"'
if not os.path.isdir("/data/giant/logs"):
    os.makedirs("/data/giant/logs", mode=0o755)
accesslog = "/data/giant/logs/gunicorn_access.log"
errorlog = "/data/giant/logs/gunicorn_error.log"
