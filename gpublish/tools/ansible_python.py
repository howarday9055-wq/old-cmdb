# -*- coding: utf8 -*-

import json
import shutil
import os
import sys
from collections import namedtuple

from ansible.parsing.dataloader import DataLoader
from ansible.vars.manager import VariableManager
from ansible.inventory.manager import InventoryManager
from ansible.playbook.play import Play
from ansible.executor.task_queue_manager import TaskQueueManager
from ansible.plugins.callback import CallbackBase
import ansible.constants as C


class ResultCallback(CallbackBase):
    def __init__(self):
        self.__out_put = {}
        super(ResultCallback, self).__init__()

    def v2_runner_on_ok(self, result, **kwargs):
        rc = result._result.get('rc', 0)
        msg = result._result.get('msg', None)
        self._out_msg = result._result.get('stdout_lines', msg)
        changed = result._result.get('changed', False)
        self.__out_put[result._host.name] = {
            "result": result._result,
            "rc": rc,
            "changed": changed,
            "failed": result.is_failed()
        }

    def v2_runner_on_failed(self, result, ignore_errors=False):
        rc = result._result.get('rc', 1)
        msg = result._result.get('msg', None)
        self._out_msg = result._result.get('stderr_lines', msg)
        changed = result._result.get('changed', False)
        self.__out_put[result._host.name] = {
            "result": self.result._result,
            "rc": rc,
            "changed": changed,
            "failed": result.is_failed()
        }

    def v2_runner_on_unreachable(self, result):
        rc = result._result.get('rc', 2)
        msg = result._result.get('msg', None)
        self._out_msg = result._result.get('stderr_lines', msg)
        changed = result._result.get('changed', False)
        self.__out_put[result._host.name] = {
            "result": self.result._result,
            "rc": rc,
            "changed": changed,
            "failed": result.is_failed()
        }

    def v2_runner_on_async_failed(self, result):
        rc = result._result.get('rc', 3)
        msg = result._result.get('msg', None)
        self._out_msg = result._result.get('stderr_lines', msg)
        changed = result._result.get('changed', False)
        self.__out_put[result._host.name] = {
            "result": self.result._result,
            "rc": rc,
            "changed": changed,
            "failed": result.is_failed()
        }

    def get_result(self):
        return self.__out_put


def run_task(host_list, task_list):
    Options = namedtuple('Options', [
        'connection', 'module_path', 'forks', 'remote_user', 'private_key_file', 'ssh_common_args',
        'ssh_extra_args', 'sftp_extra_args', 'scp_extra_args', 'become', 'become_method', 'become_user',
        'verbosity', 'check', 'timeout', 'diff'
    ])
    loader = DataLoader()
    inventory = InventoryManager(loader=loader, sources=host_list)
    variable_manager = VariableManager(loader=loader, inventory=inventory)
    options = Options(
        connection='smart',
        module_path=None,
        remote_user=None,
        forks=100,
        private_key_file=None,
        ssh_common_args=None,
        ssh_extra_args=None,
        sftp_extra_args=None,
        scp_extra_args=None,
        become=None,
        become_method=None,
        become_user=None,
        verbosity=None,
        check=False,
        timeout=5,
        diff=False
    )
    play_source = dict(
        name="Ansible Play",
        hosts=host_list,
        gather_facts='no',
        tasks=task_list
    )
    play = Play().load(play_source, variable_manager=variable_manager, loader=loader)
    tqm = None
    results_callback = ResultCallback()
    try:
        tqm = TaskQueueManager(
            inventory=inventory,
            variable_manager=variable_manager,
            loader=loader,
            options=options,
            passwords={"vault_pass": 'secret'},
            stdout_callback=results_callback,
        )
        result = tqm.run(play)
        return results_callback.get_result()
    finally:
        if tqm is not None:
            tqm.cleanup()
        shutil.rmtree(C.DEFAULT_LOCAL_TMP, True)


if __name__ == '__main__':
    # if len(sys.argv) < 3:
    #     print("Usage: python ansbile_python.py [hosts_list] [task_list]")
    #     exit(1)
    # else:
    #     if not isinstance(eval(sys.argv[1]), list) or not isinstance(eval(sys.argv[2]), list):
    #         print(sys.argv[1])
    #         print("hosts_list or task_list must be list")
    #         exit(2)
    #     else:
    #         hosts_list = sys.argv[1]
    #         task_list = sys.argv[2]
    # ntp_cron = {"action": {"module": "cron", "args": "name='ntp' minute=*/30 hour=* day=* month=* weekday=* job='/usr/sbin/ntpdate 10.20.49.210 10.20.9.100 && /sbin/hwclock -w'"}}
    # time_zone = {"action": {"module": "timezone", "args": "name='Asia/Shanghai'"}}
    echo_hostname = dict(action=dict(module='shell', args='hostname'))
    # yum_repo = {"action": {"module": "yum_repository", "args": "name=Giant-OS description=Giant file=giant baseurl=http://10.20.50.90:90/centos/6/os/$basearch/ gpgcheck=no enabled=yes"}}
    # get_version = {"action":{"module":"ansible_distribution_major_version"}}
    # task_list = [{"action": {"module": "shell", "args": "sleep 3 && hostname"}}]
    # task_list = [{"action": {"module": "copy", "args": "src=/root/test.sh dest=/tmp/"}}]   #本地复制到远程 checksum会有问题
    # task_list = [{"action": {"module": "file", "args": "dest=/tmp/test.sh mode=755 owner=root group=root"}}]
    # task_list = [{"action": {"module": "cron", "args": "name='custom xx' minute=*/3 hour=* day=* month=* weekday=* job='/usr/sbin/ntpdate 172.16.254.139'"}}]
    # task_list = [{"action": {"module": "group", "args": "gid=2015 name=nolinux"}}] # gid非必选
    # task_list = [{"action": {"module": "user", "args": "name=nolinux groups=nolinux state=present"}}] # remove=yes删除用户
    # task_list = [{"action": {"module": "yum", "args": "state=present name=vsftpd"}}] # state=removed删除包 state=present安装包
    # task_list = [{"action": {"module": "service", "args": "name=vsftpd state=restarted enabled=yes"}}] #enabled=[yes/no]打开/关闭
    # task_list = [{"action": {"module": "script", "args": "/root/aa.sh"}}] #远程执行本地脚本
    # task_list = [{"action": {"module": "ping", "args": ""}}] #查看节点是否同返回rc为pong就为通
    # task_list = [{"action": {"module": "get_url", "args": "url=http://10.20.50.90:90/centos/6/os/ dest=/tmp"}}]
    # web_base_dir = "/data/giant/webdir"
    # project = "service-api"
    # exclude_dir = os.path.join(web_base_dir, 'exclude')
    # web_dir = os.path.join(web_base_dir, project)
    # web_exclude_dir = os.path.join(exclude_dir, project)
    # remote_web_dir = "/var/www/html/"
    # rsync_task = dict(action=dict(module='synchronize', args='src=%s dest=%s delete=yes recursive=yes owner=yes group=yes perms=yes mode=push rsync_timeout=5 rsync_opts="--exclude-from=%s"' % (web_dir, remote_web_dir, web_exclude_dir)))
    facts = dict(action=dict(module="setup", args="filter=ansible_hostname"))
    task_list = [facts, ]
    # task_list = [rsync_task, ]
    hosts_list = '172.28.6.128, 172.28.6.129'
    result = run_task(hosts_list, task_list)
    print(result)

