from giant_autoops.celery import app
import requests
from opstools.config import cat_nodes_url, cluster_stats_url, cat_indices_url
import datetime
import json
import logging
import os
import urllib

logger = logging.getLogger("common")

def write_file(fn, content):
    dt = datetime.datetime.now().strftime("%Y%m%d")
    if not os.path.isdir("/data/report"):
        os.makedirs("/data/report", mode=0o755)
    assert isinstance(content, list) or isinstance(content, dict), "<%s> not list or dict" % content
    fp = os.path.join("/data/report", "%s_%s.json" % (fn, dt))
    with open(fp, 'w') as f:
        json.dump(content, f)
        logger.info("数据写入%s成功" % fp)

@app.task
def get_es_nodes_data():
    # 获取各个节点磁盘、堆内存、负载数据
    params = {
        'format': 'json',
        'h': 'ip,disk.total,disk.avail,disk.used_percent,heap.percent,load_5m'
    }
    try:
        r = requests.get(cat_nodes_url, params=params)
        res = r.json()
        write_file("es_nodes_data", res)
    except Exception as e:
        logger.error("数据写入失败，原因：%s" % e)


@app.task
def get_es_cluster_info():
    # 获取集群统计信息，如节点数、索引数、分片数、磁盘总容量和可用容量
    params = {'format': 'json'}
    try:
        r = requests.get(cluster_stats_url, params=params)
        res = r.json()
        write_file("es_cluster_info", res)
    except Exception as e:
        logger.error("数据写入失败，原因：%s" % e)


@app.task
def get_es_indices_data():
    # 获取占用容量前十的索引名称
    params = {
        'format': 'json',
        'h': 'index,pri,rep,docs.count,store.size',
        's': 'store.size:desc'
    }
    try:
        r = requests.get(cat_indices_url, params=params)
        res = r.json()
        write_file("es_indices_data", res)
    except Exception as e:
        logger.error("数据写入失败，原因：%s" % e)

if __name__ == "__main__":
    get_es_nodes_data()
    get_es_cluster_info()
    get_es_indices_data()