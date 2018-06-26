import subprocess
import os


def rsync_distribute(local_web_path, project, server, remote_web_dir, exclude_file):

    rsync_cmd = "rsync -vzrtopg --progress --exclude-from=%s %s %s:%s" % (exclude_file, local_web_path, server, remote_web_dir)
    rsync_output = subprocess.Popen(rsync_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=True)
    if rsync_output.wait() == 0:
        rsync_stdout = rsync_output.stdout.read().decode()
        # rsync_result过滤
        grep_cmd = "grep %s" % project
        ret = subprocess.Popen(grep_cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, shell=True)
        # 将rsync_result(str)转换成bytes-like object
        rsync_bytes = bytes(rsync_stdout.encode("utf-8"))
        grep_stdout = ret.communicate(input=rsync_bytes)[0]
        result_data = grep_stdout.decode()
        return {
            'server': server,
            'rc': 0,
            'result': result_data
        }
    else:
        rsync_error = rsync_output.stderr.read().decode()
        result_data = rsync_error
        return {
            'server': server,
            'rc': 1,
            'result': result_data
        }
