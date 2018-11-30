from tools.ansible_api import AnsibleAPI
from tools.distinguish_ip import is_internal_ip
from tools.mysql_cli import Mysql
from tools.custom_logging import Logger
from tools.send_mail import *
from tools.update_host_info import *
from tools.dbaccess_release import *
from git import Repo
import time
import logging
import subprocess
import os

logger = logging.getLogger("dbaccess")

allow_user_list = ['admin', 'dengchao', 'wangjialong', 'shiwenjun', 'zhangxinwang', 'liukui', 'mabo', 'lixuesong']
allow_review_user = ['admin', 'dengchao', 'wangjialong', 'shiwenjun', 'zhangxinwang', 'liukui', 'mabo', 'lixuesong',
                     'lvchen', 'shenbailing', 'zhangronghua']
allow_dbaccess_user = ['admin', 'dengchao', 'zhangxinwang', 'liukui', 'mabo']


def isValidDate(date):
    try:
        time.strptime(date, "%Y%m%d")
        return (0, "日期合法")
    except:
        return (1, "日期不合法")


def git_operation(project, git_url, git_commit, git_branch, web_base_dir):
    git_all_logs = ""  # git操作所有记录
    git_head = ""  # 记录更新HEAD
    # 已经存在的项目
    exist_project = os.listdir(web_base_dir)
    # 项目代码目录
    web_dir = os.path.join(web_base_dir, project)

    if project not in exist_project:
        # 项目第一次更新
        try:
            git_all_logs += "执行git clone操作\n"
            logger.info("执行git clone操作")
            logger.info("项目所在分支：%s" % git_branch)
            # 执行git clone
            Repo.clone_from(git_url, web_dir, branch=git_branch)

            repo = Repo(web_dir)
            git_all_logs += "执行git reset操作\n"
            logger.info("执行git reset操作")
            # 执行git reset --hard <git_commit>
            return_reset_data = repo.git.reset("--hard", git_commit)
            git_head = git_head + return_reset_data + "\n"
            git_all_logs += return_reset_data
            git_all_logs += "\n"
            logger.info(return_reset_data)
            status = True
        except Exception as e:
            git_all_logs += "执行git操作出现异常\n"
            logger.error("执行git操作出现异常")
            git_all_logs += e.stderr
            git_all_logs += "\n"
            logger.error(e)
            status = False
            return {'git_all_logs': git_all_logs, 'git_head': git_head, 'status': status}

    else:
        # 项目已存在
        # git reset --hard <git_commit>
        repo = Repo(web_dir)
        if repo.is_dirty():
            # 执行git reset --hard
            repo.git.reset("--hard", "--quiet")
            git_all_logs += "HEAD 已恢复到当前版本\n"
            logger.info("HEAD 已恢复到当前版本")
        try:
            git_all_logs += "执行git pull操作\n"
            logger.info("执行git pull操作")
            # 执行git pull
            return_pull_data = repo.git.pull()
            logger.info(return_pull_data)
            git_all_logs += return_pull_data
            git_all_logs += "\n"
            git_all_logs += "执行git reset操作\n"
            logger.info("执行git reset操作")
            # 执行git reset --hard <git_commit>
            return_reset_data = repo.git.reset("--hard", git_commit)
            git_head = git_head + return_reset_data + "\n"
            git_all_logs += return_reset_data
            git_all_logs += "\n"
            logger.info(return_reset_data)
            status = True
        except Exception as e:
            git_all_logs += "执行git操作出现异常\n"
            logger.error("执行git操作出现异常")
            git_all_logs += e.stderr
            git_all_logs += "\n"
            logger.error(e)
            status = False
            return {'git_all_logs': git_all_logs, 'git_head': git_head, 'status': status}

    # 更改代码目录权限
    chown_cmd = "chown -R root. %s" % web_dir
    res_chown = subprocess.Popen(chown_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=True)
    if res_chown.wait() == 0:
        logger.info("执行命令：%s...成功" % chown_cmd)
    else:
        logger.error("执行命令：%s...失败" % chown_cmd)
        logger.error(res_chown.stderr.read().decode())

    return {'git_all_logs': git_all_logs, 'git_head': git_head, 'status': status}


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
            'project': project,
            'server': server,
            'rc': 0,
            'result': result_data
        }
    else:
        result_data = stderrdata.decode()         # type(stderrdata) ==>> <class 'bytes'>
        return {
            'project': project,
            'server': server,
            'rc': 1,
            'result': result_data
        }