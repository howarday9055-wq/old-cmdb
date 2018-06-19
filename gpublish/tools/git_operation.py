# _*_ coding: utf-8 _*_


def git_operation(project, version, git_url):
    status = False
    logger.info("这是分割线".center(50, "#"))
    git_all_logs = ""   # git操作所有记录
    web_base_dir = "/data/giant/webdir"
    if not os.path.isdir(web_base_dir):
        os.makedirs(web_base_dir, mode0o755)
        git_all_logs += "建立web[%s]目录\n" % web_base_dir
    # 已经存在的项目
    project_list = os.listdir(web_base_dir)
    # 项目代码目录
    web_dir = os.path.join(web_base_dir, project)

    if project not in project_list:
        # 项目第一次更新
        try:
            # git clone
            git_all_logs += "执行git clone操作\n"
            logger.info("执行git clone操作")
            Repo.clone_from(git_url, web_dir)
            status = True
        except Exception as e:
            git_all_logs += "执行git clone操作出现异常\n"
            logger.error("执行git clone操作出现异常")
            git_all_logs += e.stderr
            git_all_logs += "\n"
            logger.error(e)
            status = False
        # git reset --hard <version>
        repo = Repo(web_dir)
        try:
            git_all_logs += "执行git reset操作\n"
            logger.info("执行git reset操作")
            return_reset_data = repo.git.reset("--hard", version)
            git_all_logs += return_reset_data
            git_all_logs += "\n"
            logger.info(return_reset_data)
            status = True
        except Exception as e:
            git_all_logs += "执行git reset操作出现异常\n"
            logger.error("执行git reset操作出现异常")
            git_all_logs += e.stderr
            git_all_logs += "\n"
            logger.error(e)
            status = False
    else:
        # 项目已存在
        # git reset --hard <version>
        repo = Repo(web_dir)
        if repo.is_dirty():
            repo.git.reset("--hard", "--quiet")
            git_all_logs += "HEAD 已恢复到当前版本\n"
            logger.info("HEAD 已恢复到当前版本")
        try:
            git_all_logs += "执行git reset操作\n"
            logger.info("执行git reset操作")
            return_reset_data = repo.git.reset("--hard", version)
            git_all_logs += return_reset_data
            git_all_logs += "\n"
            logger.info(return_reset_data)
            status = True
        except Exception as e:
            git_all_logs += "执行git reset操作出现异常\n"
            logger.error("执行git reset操作出现异常")
            git_all_logs += e.stderr
            git_all_logs += "\n"
            logger.error(e)
            status = False
    return {'git_all_logs': git_all_logs, 'status': status}