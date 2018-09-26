# -*- coding: utf8 -*-

from ansible.plugins.callback import CallbackBase


class CustomCallback(CallbackBase):
    def __init__(self, *args, **kwargs):
        super(CustomCallback, self).__init__(*args, **kwargs)
        self.host_ok = dict()
        self.host_failed = dict()
        self.host_unreachable = dict()
        self.result_data = dict(ok=dict(), failed=dict(), unreachable=dict())
        # self.host_skipped = dict()

    def runner_on_failed(self, host, res, *args, **kwargs):
        self.host_failed[host] = res

    def runner_on_ok(self, host, res, *args, **kwargs):
        self.host_ok[host] = res

    # def runner_on_skipped(self, host, *args, **kwargs):
    #     self.host_skipped[host] = None

    def runner_on_unreachable(self, host, res, *args, **kwargs):
        self.host_unreachable[host] = res

    def get_result(self):
        for host, result in self.host_ok.items():
            self.result_data['ok'][host] = result

        for host, result in self.host_failed.items():
            self.result_data['failed'][host] = result

        for host, result in self.host_unreachable.items():
            self.result_data['unreachable'][host] = result
        return self.result_data
