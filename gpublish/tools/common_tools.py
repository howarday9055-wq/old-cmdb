#!/usr/bin/env python
# _*_ coding: utf-8 _*_
"""
Name: common_tools.py
Author: dengchao
Time: 2017/11/10 15:40
[If you risk nothing, then you risk anything]
"""

import time
import datetime
import subprocess
import commands
import smtplib
from email.header import Header
from email.mime.text import MIMEText
import logging


def show_datetime(mode):
    """
    mode is 'day', 'hour' or 'minute'
    返回此格式171110, 171110-15,171110-1540当前时间
    """

    if mode == 'day':
        now = time.localtime()
        format_now = time.strftime('%y%m%d', now)
    elif mode == 'hour':
        now = time.localtime()
        format_now = time.strftime('%y%m%d-%H', now)
    elif mode == 'minute':
        now = time.localtime()
        format_now = time.strftime('%y%m%d-%H%M', now)
    return format_now


def show_before_datetime(mode):
    """
    mode is 'hour' or 'minute'
    返回此格式171110-15,171110-1540前1小时、前5分钟时间
    """

    if mode == 'hour':
        now = datetime.datetime.now()
        before_1h_now = now - datetime.timedelta(hours=1)
        before_format = datetime.datetime.strftime(before_1h_now, '%y%m%d-%H')

    if mode == 'minute':
        now = datetime.datetime.now()
        before_5m_now = now - datetime.timedelta(minutes=5)
        before_format = datetime.datetime.strftime(before_5m_now, '%y%m%d-%H%M')
    return before_format


def show_before_long_datetime(mode):
    """
    mode is 'hour' or 'minute'
    返回此格式171110-15,171110-1540前2小时、前30分钟时间
    """

    if mode == 'hour':
        now = datetime.datetime.now()
        before_2h = now - datetime.timedelta(hours=2)
        before_format = datetime.datetime.strftime(before_2h, '%y%m%d-%H')
    if mode == 'minute':
        now = datetime.datetime.now()
        before_30m = now - datetime.timedelta(minutes=30)
        before_format = datetime.datetime.strftime(before_30m, '%y%m%d-%H%M')
    return before_format


def show_full_datetime(mode):
    """
    mode is 'hour', 'minute' or 'second'
    返回此格式2017-11-10 15, 2017-11-10 15:40, 2017-11-10 15:40:25当前时间
    """
    now = datetime.datetime.now()
    if mode == 'day':
        full_format_now = datetime.datetime.strftime(now, '%Y-%m-%d')
    elif mode == 'hour':
        full_format_now = datetime.datetime.strftime(now, '%Y-%m-%d %H')
    elif mode == 'minute':
        full_format_now = datetime.datetime.strftime(now, '%Y-%m-%d %H:%M')
    elif mode == 'second':
        full_format_now = datetime.datetime.strftime(now, '%Y-%m-%d %H:%M:%S')
    return full_format_now


def show_long_datetime(mode):
    """
    mode is 'hour', 'minute' or 'second'
    返回此格式20171110, 2017111015, 201711101540当前时间
    """

    if mode == 'day':
        now = datetime.datetime.now()
        full_format_now = datetime.datetime.strftime(now, '%Y%m%d')
    elif mode == 'hour':
        now = datetime.datetime.now()
        full_format_now = datetime.datetime.strftime(now, '%Y%m%d%H')
    elif mode == 'minute':
        now = datetime.datetime.now()
        full_format_now = datetime.datetime.strftime(now, '%Y%m%d%H%M')
    elif mode == 'second':
        now = datetime.datetime.now()
        full_format_now = datetime.datetime.strftime(now, '%Y%m%d%H%M%S')
    return full_format_now


def notice(level, message=None):
    now = show_full_datetime('second')
    if level == 'warn':
        print "\033[33m[%s] %s\033[0m" % (now, message)
    elif level == 'error':
        print "\033[31m[%s] %s\033[0m" % (now, message)
    elif level == 'info':
        print "\033[32m[%s] %s\033[0m" % (now, message)
    elif level == "debug":
        print "[%s] %s" % (now, message)



def get_file(local_dir):
    # 扫描目录下有多少类文件
    cmd = "ls %s | awk -F'.log.1' '{print $1}' | sort -u" % local_dir
    res_ls = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE)
    list_file = res_ls.communicate()[0].splitlines()

    # 分类每小时尾缀文件和每5分钟尾缀文件
    list_file_5m = []
    list_file_1h = []
    for fn in list_file:
        if '5m' in fn:
            list_file_5m.append(fn)
        else:
            list_file_1h.append(fn)
    return {'5m': list_file_5m, '1h': list_file_1h}


config = {
    "from_name": "admin@ztgame.com.cn",
    "from_addr": "admin@ztgame.com.cn",
    "to_addr": ['dengchao@ztgame.com'],
    "serverip": "172.30.101.110",
    "serverport": "25",
    "username": "ztgame@ztgame.com.cn",
    "password": "123456",
}


def sendemail(content, subject, **kwargs):
    ret = True
    from_name = kwargs.get('from_name')
    from_addr = kwargs.get('from_addr')
    to_addr = kwargs['to_addr']
    serverip = kwargs['serverip']
    serverport = kwargs['serverport']
    username = kwargs['username']
    password = kwargs['password']
    #################################################################
    msg = MIMEText(content, _subtype='html', _charset='utf-8')
    msg['Subject'] = Header(subject, 'utf-8')
    msg['From'] = Header(from_name, 'utf-8')
    msg['To'] = ",".join(to_addr)
    try:
        s = smtplib.SMTP(serverip, serverport)
        s.login(username, password)
        s.sendmail(from_addr, to_addr, msg.as_string())
        s.quit()
        notice("debug", "邮件发送成功")
    #################################################################
    except Exception as err:
        notice("warn", "邮件发送不成功, 原因: %s" % err)
        ret = False
    return ret


# 得到具体路径
def get_ab_path(remote_dir):
    """ftp 切换目录时候没法使用通配符，通过挂载在10.20.49.196上的目录得到具体路径
    将remote_dir替换成具体路径
    比如：/pingtai/10.20.9.101/*/tmp/*/pt_login/ 替换成
    /pingtai/10.20.9.101/00-00-0a-14-09-65/tmp/web_bj_9_101.mobileztgame/pt_login/
    返回目标机器对应的目录
    """
    dir_name_196 = "/datacenter/10.10.102.67" + remote_dir
    cmd1 = 'ssh -i /root/.ssh/web_yp_49_196_rsa  -o StrictHostKeyChecking=no -o ConnectTimeout=3 \
    10.20.49.196 "ls -ld %s"' % dir_name_196
    ret1 = subprocess.Popen(cmd1, shell=True, stdout=subprocess.PIPE)
    ret2 = subprocess.Popen("awk '{print $NF}'", shell=True, stdin=ret1.stdout, stdout=subprocess.PIPE)
    process = ret2.communicate()[0].splitlines()[0].split('/')[3:]
    ab_path = "/" + "/".join(process)
    return ab_path


# 获取本机IP
def get_ip(net_card):
    cmd = """/sbin/ifconfig %s | grep "inet addr" | awk '{print $2}' | awk -F":" '{print $2}'""" % net_card
    ip = commands.getoutput(cmd)
    return ip


# 传输文件
def makeup_ftp(ftp_ip, spec_remote_dir, local_path):
    """
    通过ftp（使用mput.sh）传输到目标机器
    传输成功返回True
    """
    scripts = "/data/tools/mput_ftp.sh"
    cmd = "/bin/sh %s %s %s %s" % (scripts, ftp_ip, spec_remote_dir, local_path)
    status, output = commands.getstatusoutput(cmd)
    if status == 0 and "#" in output:
        ret = True
    else:
        msg = "ftp补传失败, 原因: %s" % output
        notice("error", msg)
        logging.error(msg)
        ret = False
    return ret


def makeup_scp(lfp, rip, remote_dir):
    """
    rip: 主机名或IP
    lfp: 源文件路径
    remote_dir: 目标文件所在目录
    """
    ret = False
    remote_user = "ptai_syn"
    cmd = 'scp -i /root/.ssh/id_rsa %s %s@%s:%s' % (lfp, remote_user, rip, remote_dir)
    status, output = commands.getstatusoutput(cmd)
    if status == 0:
        ret = True
    return ret


# 检测文件
def check(rip, destfile):
    """
    通过挂载在10.20.49.196机器上的目录检查文件是否存在
    destfile: 目标机器文件具体路径
    /pingtai/10.20.9.101/00-00-0a-14-09-65/tmp/web_bj_9_101.mobileztgame/pt_login/passport_login.5m.log.171129-0505
    存在返回True，否则返回False
    """
    ret = True
    path_196 = "/datacenter/" + rip + destfile
    cmd = 'ssh -i /root/.ssh/web_yp_49_196_rsa -o StrictHostKeyChecking=no -o ConnectTimeout=3 10.20.49.196 "ls %s"' \
          % path_196
    status, output = commands.getstatusoutput(cmd)
    if status != 0:
        ret = False
    return ret


def check_ad(rip, destfile):
    """
    rip: 主机名或IP
    destfile: 远程主机文件路径
    """
    ret = True
    remote_user = "ptai_syn"
    cmd = 'ssh -i /root/.ssh/id_rsa -o StrictHostKeyChecking=no -o ConnectTimeout=5 -o ConnectionAttempts=3  \
    %s@%s "ls %s"' % (remote_user, rip, destfile)
    status, output = commands.getstatusoutput(cmd)
    if status != 0:
        ret = False
    return ret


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
