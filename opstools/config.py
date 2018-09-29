import urllib

es_base_url = "http://10.20.49.225:19200/"
cat_nodes_url = urllib.parse.urljoin(es_base_url, '/_cat/nodes')
cluster_stats_url = urllib.parse.urljoin(es_base_url, '/_cluster/stats')
cat_indices_url = urllib.parse.urljoin(es_base_url, '/_cat/indices')