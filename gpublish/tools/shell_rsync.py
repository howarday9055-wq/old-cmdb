import subprocess
import os


def rsync_distribute(local_web_path, project, server, remote_web_dir, exclude_file):

    rsync_cmd = "rsync -vzrtopgl --progress --timeout=3 --exclude-from=%s %s %s:%s" % (exclude_file, local_web_path, server, remote_web_dir)
    rsync_output = subprocess.Popen(rsync_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=True, close_fds=True)
    stdoutdata, stderrdata = rsync_output.communicate()     # type(stdoutdata) ==>> <class 'bytes'>
    if rsync_output.returncode == 0:
        grep_cmd = "grep %s" % project
        ret = subprocess.Popen(grep_cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, shell=True, close_fds=True)
        grep_stdout = ret.communicate(input=stdoutdata)[0]
        result_data = grep_stdout.decode()
        return {
            'server': server,
            'rc': 0,
            'result': result_data
        }
    else:
        result_data = stderrdata.decode()         # type(stderrdata) ==>> <class 'bytes'>
        return {
            'server': server,
            'rc': 1,
            'result': result_data
        }
