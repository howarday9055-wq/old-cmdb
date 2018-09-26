from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from ansible_tools import models
from django.contrib.auth.models import User

import logging
import json
import subprocess
import datetime
import re

logger = logging.getLogger('ansible_tools')


class ExecutePlaybook(object):
    def __init__(self, **kwargs):
        self._playbook = kwargs.pop('playbook', None)
        self._inventory = kwargs.pop('inventory', None)
        self._extra_vars = kwargs.pop('extra_vars', None)
        self._check = kwargs.pop('if_check', None)
        self._list_hosts = kwargs.pop('if_list_hosts', None)
        self._list_tags = kwargs.pop('if_list_tags', None)
        self.logger = logging.getLogger('ansible_tools')

    def parse_extra_vars(self):
        self.logger.info("提供的变量：")
        self.logger.info("\n" + self._extra_vars)
        if self._extra_vars and '\r\n' in self._extra_vars:
            extra_vars = " ".join(self._extra_vars.split("\r\n"))
            self.logger.info("提供的变量符合语法")
            return (0, extra_vars)
        elif " " in self._extra_vars:
            self.logger.error("提供的变量不符合语法")
            return (1, "%s不合规" % self._extra_vars)
        elif not self._extra_vars:
            self.logger.info("未提供变量")
            return (0, self._extra_vars)

    def set_cmd(self):
        status, extra_vars = self.parse_extra_vars()
        check_opt = '--check' if self._check == "true" else ''
        list_tags_opt = '--list-tags' if self._list_tags == "true" else ''
        list_hosts_opt = '--list-hosts' if self._list_hosts == "true" else ''
        if status == 0:
            cmd = 'ansible-playbook %s -i %s -e "%s" %s %s %s' % (
                self._playbook,
                self._inventory,
                extra_vars,
                check_opt,
                list_tags_opt,
                list_hosts_opt
            )
            return {
                'rc': 0,
                'cmd': cmd,
                'ret_text': 'ok'
            }
        else:
            return {
                'rc': 1,
                'cmd': None,
                'ret_text': '提供的变量%s不合语法！'
            }

    def run_playbook(self):
        cmd_result = self.set_cmd()
        if cmd_result['rc'] == 0:
            cmd = cmd_result['cmd']
            self.logger.info("执行ansible-playbook命令...")
            self.logger.info(cmd)
            try:
                res = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=True)
                res_stdout, res_stderr = res.communicate()
                return {
                    'rc': 0,
                    'ret_text': res_stderr.decode() + res_stdout.decode()
                }
            except Exception as e:
                return {
                    'rc': 1,
                    'ret_text': e
                }
        else:
            return {
                'rc': 1,
                'ret_text': '提供的变量%s不合语法！'
            }


def judge_status(content):
    ok_list = re.findall("ok=\d*", content)
    changed_list = re.findall("changed=\d*", content)
    unreachable_list = re.findall("unreachable=\d*", content)
    failed_list = re.findall("failed=\d*", content)
    status_dict = {
        'ok': 0,
        'changed': 0,
        'unreachable': 0,
        'failed': 0
    }
    def loop_item(item):
        for i in item:
            if int(i.split("=")[1]) >= 1:
                status_dict[i.split("=")[0]] += 1
    loop_item(ok_list)
    loop_item(changed_list)
    loop_item(unreachable_list)
    loop_item(failed_list)
    return status_dict


@login_required
def playbook_execute(request, id):
    username = request.user.username
    if request.method == "POST":
        # POST参数
        if_check = request.POST.get("if_check")
        if_list_tags = request.POST.get("if_list_tags")
        if_list_hosts = request.POST.get("if_list_hosts")
        print(if_check, if_list_tags, if_list_hosts)
        try:
            # 根据ID获取相关参数
            playbook_ins = models.Playbooks.objects.get(pk=id)
            inventory = playbook_ins.inventory_place
            playbook = playbook_ins.playbook
            extra_vars = playbook_ins.extra_vars
            # playbook开始执行
            exe_playbook = ExecutePlaybook(
                inventory = inventory,
                playbook = playbook,
                extra_vars = extra_vars,
                if_check = if_check,
                if_list_tags = if_list_tags,
                if_list_hosts = if_list_hosts
            )
            # 执行开始时间
            start_time = datetime.datetime.now().strftime("%m/%d/%Y %H:%M:%S")
            result = exe_playbook.run_playbook()
            # 执行结束时间
            stop_time = datetime.datetime.now().strftime("%m/%d/%Y %H:%M:%S")
            return_text = result['ret_text']
            if result['rc'] == 1:
                logger.error("执行playbook %s出错" % playbook)
                logger.error(result['ret_text'])

                # 操作记录入数据库
                status_txt = "Failed"
                his = models.History(
                    executor=User.objects.get(username=username),
                    exe_playbook=playbook,
                    status=3
                )
                his.save()
                # return render(request, 'ansible_tools/playbook_result.html', locals())
                return_data = {
                    "inventory": inventory,
                    "return_text": return_text,
                    "status_txt": status_txt,
                    "playbook": playbook,
                    "start_time": start_time,
                    "stop_time": stop_time,
                    "extra_vars": extra_vars,
                }
                return JsonResponse(return_data)
            elif result['rc'] == 0:
                logger.info("执行playbook %s成功" % playbook)
                status_res = judge_status(return_text)
                status_txt = "OK"
                status = 0
                if status_res['failed'] >= 1:
                    status_txt = 'FAILED'
                    status = 3
                elif status_res['unreachable'] >= 1:
                    status_txt = 'UNREACHABLE'
                    status = 2
                elif status_res['changed'] >= 1:
                    status_txt = 'CHANGED'
                    status = 1
                elif status_res['ok'] >= 1:
                    status_txt = 'OK'
                    status = 0
                # 操作记录入数据库
                his = models.History(
                    executor=User.objects.get(username=username),
                    exe_playbook=playbook,
                    status=status
                )
                his.save()
                # return render(request, 'ansible_tools/playbook_result.html', locals())
                return_data = {
                    "inventory": inventory,
                    "return_text": return_text,
                    "status_txt": status_txt,
                    "playbook": playbook,
                    "start_time": start_time,
                    "stop_time": stop_time,
                    "extra_vars": extra_vars,
                }
                return JsonResponse(return_data)
        except Exception as e:
            logger.error("程序代码出错")
            logger.error("原因: %s" % e)
            return_text = e
            status = 3
            status_txt = "FAILED"
            # 操作记录入数据库
            his = models.History(
                executor=User.objects.get(username=username),
                exe_playbook="程序代码出错：%s" % e,
                status=status
            )
            his.save()
            stop_time = datetime.datetime.now().strftime("%m/%d/%Y %H:%M:%S")
            # return render(request, 'ansible_tools/playbook_result.html', locals())
            return_data = {
                "inventory": "",
                "return_text": return_text,
                "status_txt": status_txt,
                "playbook": "",
                "start_time": "",
                "stop_time": stop_time,
                "extra_vars": "",
            }
            return JsonResponse(return_data)
