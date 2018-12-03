import os

# 172.28.161.150上各项目代码根目录
web_local_base_dir = "/data/giant/webdir/online_project"
if not os.path.isdir(web_local_base_dir):
    os.makedirs(web_local_base_dir, mode=0o755)

# 各项目排除根目录
exclude_base_dir = os.path.join(web_local_base_dir, 'exclude')
if not os.path.isdir(exclude_base_dir):
    os.makedirs(exclude_base_dir, mode=0o755)

# 各项目排除文件
def make_exclude_file(project):
    exclude_project_file = os.path.join(exclude_base_dir, project)
    if not os.path.isfile(exclude_project_file):
        with open(exclude_project_file, 'a') as f:
            f.write(".git\n")
            f.write(".svn\n")
            f.write(".gitignore\n")
    return exclude_project_file

# 记录版本号
def record_git_commit(base_dir, git_commit):
    version_path = os.path.join(base_dir, "GVersion.txt")
    with open(version_path, "w") as f:
        f.write(git_commit)
        f.write("\n")

# 子项目发布日志
log_base_dir = "/data/giant/logdir"
if not os.path.isdir(log_base_dir):
    os.makedirs(log_base_dir, mode=0o755)


def append_release_logs(content, sub_project, git_commit):
    log_dir = os.path.join(log_base_dir, sub_project)
    if not os.path.isdir(log_dir):
        os.makedirs(log_dir, mode=0o755)
    log_file_path = os.path.join(log_dir, 'release_%s.log' % git_commit)
    with open(log_file_path, 'a+') as f:
        f.write(content)
        f.write("\n")

