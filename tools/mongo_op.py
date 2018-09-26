# -*- coding: utf-8 -*-

import pymongo
from data_lib.db_data import mongo_config
import logging

mongo_default_config = mongo_config['default']
default_host = mongo_default_config['host']
default_port = mongo_default_config['port']
default_db = mongo_default_config['db']

class OperaMongo(object):
    def __init__(self, host=default_host, port=default_port, db=default_db):
        self._host = host
        self._port = port
        self.logger = logging.getLogger('database')

        # 连接MongoDB
        self._connect = pymongo.MongoClient(host=self._host, port=self._port)
        # 连接数据库
        self._db = self._connect[db]

        self.log_prefix = 'MongoDB({host}:{port}) '.format(host=self._host, port=self._port)

        try:
            user = mongo_default_config['user']
            passwd = mongo_default_config['pwd']
            self._auth = self._db.authenticate(user, passwd)
            if self._auth:
                self.logger.info(self.log_prefix + '连接成功')
            else:
                self.logger.error(self.log_prefix + '连接失败，原因：%s' % self._auth)
        except Exception as e:
            self.logger.error(self.log_prefix + '连接失败，原因：%s' % e)

    def connect(self):
        return self._connect


    def insert(self, content, many=False):
        # 插入
        pass


    def find(self, filter_dict=None, many=False):
        # 查询
        pass


    def update(self, match_query, new_values, many=False):
        # 更新
        pass

    def delete(self, match_query, many=False):
        # 删除
        pass




