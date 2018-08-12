#!/usr/bin/env python
# _*_ coding: utf-8 _*_
"""
Name: custom_logging.py
Author: Frank
Time: 2018/8/12 0:17
[If you risk nothing, then you risk anything]
"""

import logging


class Logger(object):
    def __init__(self, name, path, level=logging.INFO):
        self.logger = logging.getLogger(name)               # Logger记录器
        self.logger.setLevel(level)
        fmt = "%(asctime)s %(levelname)s %(message)s"
        datefmt = "%Y-%d-%m %H:%M:%S"
        formatter = logging.Formatter(fmt, datefmt)         # Formatter格式化器
        fh = logging.FileHandler(path)                      # Handler处理器
        fh.setFormatter(formatter)
        fh.setLevel(level)
        self.logger.addHandler(fh)
        """
        logging.critical()
        logging.error()
        logging.warn()
        logging.info()
        logging.debug()
        """

    def debug(self, message):
        self.logger.debug(message)

    def info(self, message):
        self.logger.info(message)

    def warn(self, message):
        self.logger.warn(message)

    def error(self, message):
        self.logger.error(message)

    def critical(self, message):
        self.logger.critical(message)
