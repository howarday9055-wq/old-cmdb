#!/usr/bin/env python
# _*_ coding: utf-8 _*_
"""
Name: send_mail.py
Author: Frank
Time: 2018/8/12 0:17
[If you risk nothing, then you risk anything]
"""

import smtplib
from email.header import Header
from email.mime.text import MIMEText
import jinja2

config = {
    "from_name": "admin@ztgame.com.cn",
    "from_addr": "admin@ztgame.com.cn",
    "to_addr": ['dengchao@ztgame.com'],
    "serverip": "172.30.101.110",
    "serverport": "25",
    "username": "ztgame@ztgame.com.cn",
    "password": "123456",
}


def render_template(template_html, **kwargs):
    base_dir = "/data/giant/template_html/"
    env = jinja2.Environment(
        loader=jinja2.FileSystemLoader(base_dir)
    )
    return env.get_template(template_html).render(kwargs)


def sendemail(content, subject, **kwargs):
    status = 1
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
        msg = "邮件发送成功"
        status = 0
    #################################################################
    except Exception as err:
        msg = "邮件发送不成功, 原因: %s" % err
    return {"status": status, "msg": msg}
