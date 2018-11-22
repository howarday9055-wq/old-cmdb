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
    logger.info("这是分割线".center(30, "#"))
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
    res_chown = subprocess.Popen("chown -R root. %s" % web_dir, stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=True)
    if res_chown.wait() == 0:
        logger.info("%s目录的权限修改为ptweb...成功" % web_dir)
    else:
        logger.error("%s目录的权限修改为ptweb...失败" % web_dir)
        logger.error(res_chown.stdout.read().decode())

    return {'git_all_logs': git_all_logs, 'git_head': git_head, 'status': status}
