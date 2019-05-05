# -*- coding: utf8 -*-

from collections import namedtuple
from ansible.parsing.dataloader import DataLoader
from ansible.inventory.manager import InventoryManager
from ansible.vars.manager import VariableManager
from ansible.playbook.play import Play
from ansible.executor.task_queue_manager import TaskQueueManager
from ansible.executor.playbook_executor import PlaybookExecutor
from ansible.plugins.callback import CallbackBase
import ansible.constants as C
import shutil
from ansible.plugins.callback.default import CallbackModule as DefaultCallback


class ResultCallback(CallbackBase):
    def __init__(self, *args, **kwargs):
        super(ResultCallback, self).__init__(*args, **kwargs)
        self.host_ok = {}
        self.host_failed = {}
        self.host_unreachable = {}

    def v2_runner_on_ok(self, result, *args, **kwargs):
        self.host_ok[result._host.get_name()] = result

    def v2_runner_on_failed(self, result, *args, **kwargs):
        self.host_failed[result._host.get_name()] = result

    def v2_runner_on_unreachable(self, result, *args, **kwargs):
        self.host_unreachable[result._host.get_name()] = result

    def get_result(self):
        self.results_raw = dict(success=dict(), failed=dict(), unreachable=dict())
        for host, result in self.host_ok.items():
            self.results_raw['success'][host] = result._result

        for host, result in self.host_failed.items():
            self.results_raw['failed'][host] = result._result

        for host, reuslt in self.host_unreachable.items():
            self.results_raw['unreachable'][host] = result._result
        return self.results_raw


class PlaybookCallback(CallbackBase):
    def __init__(self, *args, **kwargs):
        super(PlaybookCallback, self).__init__(*args, **kwargs)
        self.task_ok = {}
        self.task_skipped = {}
        self.task_failed = {}
        self.task_status = {}
        self.task_unreachable = {}

    def v2_runner_on_ok(self, result, *args, **kwargs):
        self.task_ok[result._host.get_name()] = result

    def v2_runner_on_skipped(self, result, *args, **kwargs):
        self.task_skipped[result._host.get_name()] = result

    def v2_runner_on_failed(self, result, *args, **kwargs):
        self.task_failed[result._host.get_name()] = result

    def v2_runner_on_unreachable(self, result, *args, **kwargs):
        self.task_unreachable[result._host.get_name()] = result

    def v2_playbook_on_stats(self, stats, *args, **kwargs):
        hosts = sorted(stats.processed.keys())
        for h in hosts:
            t = stats.summarize(h)
            self.task_status[h] = {
                'ok': t['ok'],
                'changed': t['changed'],
                'unreachable': t['unreachable'],
                'skipped': t['skipped'],
                'failed': t['failures']
            }



class AnsibleAPI(object):
    # 使用ansible api 执行ad-hoc、playbook
    def __init__(self, sources=[]):
        self.Options = namedtuple("Options", ["connection", "module_path", "forks", "remote_user", "private_key_file",
                                              "ssh_common_args", "ssh_extra_args", "sftp_extra_args", "scp_extra_args",
                                              "become", "become_method", "become_user", "verbosity", "check", "timeout",
                                              "listhosts", "listtasks", "listtags","syntax", "diff"])

        self.options = self.Options(connection="smart", module_path=None, forks=100, remote_user=None,
                                    private_key_file=None, ssh_extra_args=None, sftp_extra_args=None, scp_extra_args=None,
                                    become=None, become_method=None, become_user=None, verbosity=None, check=False,
                                    timeout=5, listhosts=None, listtasks=None, listtags=None, syntax=None, diff=False)
        self.loader = DataLoader()
        self.inventory = InventoryManager(self.loader, sources=sources)
        self.variable = VariableManager(loader=self.loader, inventory=self.inventory)
        self.passwords = dict()
        self.results_callback = DefaultCallback()

    def run_adhoc(self, host_list, task_list):
        play_source = dict(
            name="Ansible Play",
            hosts=host_list,
            gather_facts="no",
            tasks=task_list
        )
        play = Play().load(play_source, variable_manager=self.variable, loader=self.loader)
        tqm = None
        try:
            tqm = TaskQueueManager(
                inventory=self.inventory,
                variable_manager=self.variable,
                loader=self.loader,
                options=self.options,
                passwords=self.passwords,
                stdout_callback=self.results_callback
            )
            result = tqm.run(play)
        finally:
            if tqm is not None:
                tqm.cleanup()
            shutil.rmtree(C.DEFAULT_LOCAL_TMP, True)
        return (result, self.results_callback.get_result())

    def run_playbook(self, playbook_path=[], extra_vars={}):
        self.variable.extra_vars = extra_vars
        playbook = PlaybookExecutor(playbook_path,
                                    self.inventory,
                                    self.variable,
                                    self.loader,
                                    self.options,
                                    self.passwords)
        playbook._tqm._stdout_callback = self.results_callback
        result = playbook.run()
        # return json.dumps((result, self.results_callback))
        return (result, self.results_callback)

if __name__ == "__main__":
    import json

    a = AnsibleAPI(sources=["/opt/ansible/playbook/hosts/test.hosts"])
    yml_path = "/opt/ansible/playbook/test_server.yml"
    extra_vars = {"hosts": "test_server"}
    result = a.run_playbook(playbook_path=[yml_path, ], extra_vars=extra_vars)
    print(result)
