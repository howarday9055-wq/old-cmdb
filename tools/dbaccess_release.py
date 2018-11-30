import zipfile
import paramiko
import logging

logger = logging.getLogger('dbaccess')


def unzip_file(zip_file, target_dir):
    try:
        zip_file = zipfile.ZipFile(zip_file, mode='r')
        zip_file.extractall(target_dir)
        return {'RC': 0, 'RETURN': '解压成功'}
    except Exception as e:
        return {'RC': 1, 'RETURN': e}


def remote_command(host, cmd):
    try:
        client = OperaHost(host)
        res = client.exec_command(cmd)
        client.close()
        if res['RC'] == 0:
            return {"HOST": host, "CMD": cmd, "RC": 0, "RETURN": res['RETURN']}
        else:
            return {"HOST": host, "CMD": cmd, "RC": 1, "RETURN": res['RETURN']}
    except Exception as e:
        logger.error("连接%s异常：%s" % (host, e))
        return {"HOST": host, "CMD": cmd, "RC": 1, "RETURN": str(e)}


class OperaHost(object):
    # 封装paramiko，连接ip，执行cmd，返回结果
    def __init__(self, ip):
        self.ip = ip
        self.user = 'root'
        self._rsa = '/root/.ssh/id_rsa'
        self.timeout = 5
        self.ssh = paramiko.SSHClient()
        self.ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy)
        self.ssh.connect(self.ip, username=self.user, key_filename=self._rsa, timeout=self.timeout)

    def exec_command(self, cmd):
        stdin, stdout, stderr = self.ssh.exec_command(cmd, timeout=self.timeout)
        stdin.close()
        res_stdout = stdout.readlines()
        res_stderr = stderr.readlines()
        if len(res_stderr) == 0:
            return {
                "RC": 0,
                "RETURN": res_stdout
            }
        else:
            return {
                "RC": 1,
                "RETURN": res_stderr
            }

    def close(self):
        self.ssh.close()

