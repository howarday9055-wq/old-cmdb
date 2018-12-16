from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.urls import reverse
from django.http import HttpResponse, JsonResponse
from multiprocessing import Pool
from collections import defaultdict
from dbaccess import models
from tools import git_operation, rsync_distribute
from tools.dbaccess_release import *
from tools import allow_dbaccess_user, isValidDate
import logging
import os, subprocess, shutil
from dbaccess.configs import *
import time

# Create your views here.

logger = logging.getLogger("dbaccess")


# 提交页面
@login_required
def submit_release(request):
    if request.method == "GET":
        db_projects_all = models.DBProjects.objects.all()
        return render(request, 'dbaccess/submit_release.html', locals())

    if request.method == "POST":
        submit_project = request.POST.get('submit_project')
        submit_git_version = request.POST.get('submit_git_version')[0:25]
        submit_date_version = request.POST.get('submit_date_version')
        submit_bin_version = request.POST.get('submit_bin_version')
        submit_content = request.POST.get('submit_content')
        
        # 校验sumit_web_version是否合法
        submit_result = isValidDate(submit_date_version)
        if submit_result[0] == 1:
            messages.add_message(request, messages.ERROR, "日期版本号(%s)不合法" % submit_date_version)
            return redirect(reverse('dbaccess:submit_release'))
        
        # 确保同一个项目git commit唯一性
        exist_git_version_set = models.ProjectSubmitRecords.objects.values_list('git_version').filter(project=submit_project)
        if len(exist_git_version_set) > 0:
            exist_git_version_list = []
            for ev in exist_git_version_set:
                exist_git_version_list.append(ev[0])
            if submit_git_version in exist_git_version_list:
                messages.add_message(request, messages.ERROR, "Git Commit(%s)已存在" % submit_git_version)
                return redirect(reverse('dbaccess:submit_release'))
        
        # 将提交数据写入ProjectSubmitRecords
        try:
            pr = models.ProjectSubmitRecords(
                project=submit_project,
                git_version=submit_git_version,
                date_version=submit_date_version,
                bin_version=submit_bin_version,
                content=submit_content,
                submitter=User.objects.get(username=request.user.username).first_name
            )
            pr.save()
        except Exception as e:
            logger.error("数据写入ProjectSubmitRecords...错误，原因：%s" % e)
            messages.add_message(request, messages.ERROR, "数据库写入异常，请联系管理员！")
            return redirect(reverse('dbaccess:submit_release'))
        return redirect(reverse('dbaccess:db_projects_list'))


# 已提交项目列表页面
@login_required
def db_projects_list(request):
    db_projects_all = models.ProjectSubmitRecords.objects.all()
    return render(request, 'dbaccess/projects_list.html', locals())

# 发布详情页(子项目可选、机器数量可选)
@login_required
def release_details(request, project, git_commit):
    # 允许指定用户访问
    if request.user.username not in allow_dbaccess_user:
        return render(request, 'dbaccess/403.html',
                      {'username': User.objects.get(username=request.user.username).first_name})

    if request.method == "GET":
        # 项目提交记录
        psr = get_object_or_404(models.ProjectSubmitRecords, git_version=git_commit, project=project)
        # 此项目的子项目
        sub_projects_all = models.DBProjects.objects.get(project=project).sub_project.all()
        # 获取所有机器IP按机房分类
        idc_ip = defaultdict(list)
        web_hosts_all = models.DBHosts.objects.all()
        for host in web_hosts_all:
            idc_ip[host.idc].append(host.ip)
        idc_ip = dict(idc_ip)
        return render(request, 'dbaccess/release_details.html', locals())

    if request.method == "POST":
        # 获取POST数据
        # 版本信息
        project = request.POST.get("release_project")
        git_version = request.POST.get("release_git_version")
        date_version = request.POST.get("release_date_version")
        bin_version = request.POST.get("release_bin_version")
        # 发布的子项目
        sub_projects = request.POST.getlist("release_sub_projects")
        # 发布的机器IP
        web_hosts = request.POST.getlist("release_web_hosts")

        # 从DBProjects获取git仓库地址和git分支
        pro_ins = models.DBProjects.objects.get(project=project)
        git_url = pro_ins.git_url
        git_branch = pro_ins.git_branch

        # 161.150代码存储目录，排除文件路径
        web_local_dir = os.path.join(web_local_base_dir, project)
        exclude_project_file = make_exclude_file(project)

        logger.info("这是分割线".center(30, "#"))
        logger.info("获取数据：%s" % locals())
        # ######################################从git仓库拉取代码######################################
        git_result = git_operation(project, git_url, git_version, git_branch, web_local_base_dir)
        if not git_result['status']:
            data1 = git_result['git_all_logs']
            return render(request, 'dbaccess/release_project_result.html', locals())

        # ######################################代码处理(解压、权限)######################################
        # 解压二进制文件
        zip_bin_file_path = os.path.join(web_local_base_dir, project, date_version, bin_version + '.zip')
        # 解压后的文件存储到/data/giant/webdir/online_project/{project}/{date_version}/{project}
        new_web_local_dir = os.path.join(web_local_dir, date_version, project)
        unzip_result = unzip_file(zip_bin_file_path, new_web_local_dir)
        if unzip_result['RC'] == 0:
            logger.info("文件：%s...解压成功" % zip_bin_file_path)
            # 授予二进制文件可执行权限
            bin_file_path = os.path.join(new_web_local_dir, bin_version)
            res_chmod = subprocess.Popen("chmod +x %s" % bin_file_path, stdout=subprocess.PIPE,
                                         stderr=subprocess.PIPE,
                                         shell=True)
            if res_chmod.wait() == 0:
                logger.info("文件：%s，授予执行权限...成功" % bin_file_path)
            else:
                logger.error("文件：%s，授予执行权限...失败" % bin_file_path)
                logger.error(res_chmod.stdout.read().decode())
        else:
            logger.error("文件：%s...解压失败：%s" % (zip_bin_file_path, unzip_result['RETURN']))

        # 记录版本号
        record_git_commit(new_web_local_dir, git_version)

        # ######################################发布线上以及相关操作######################################
        logger.info("开始分发到线上机器...\n")
        release_sub_project_result = defaultdict(dict)
        #
        flag = 0
        for sub_project in sub_projects:
            # 该项目的机器
            all_hosts_of_sub_project = []
            query_web_hosts_all = models.DBSubProjects.objects.get(sub_project=sub_project).web_hosts.values_list("ip")
            for host in query_web_hosts_all:
                all_hosts_of_sub_project.append(host[0])
            to_released_hosts = []
            # 提交的机器web_hosts中属于该项目的机器
            for host in web_hosts:
                if host in all_hosts_of_sub_project:
                    to_released_hosts.append(host)
            
            if len(to_released_hosts) == 0:
                logger.warning("本次提交的机器%s都不属于%s项目" % (web_hosts, sub_project))
                flag += 1       # 如果提交的子项目没有一台可发布机器，flag加1
                continue
            else:
                logger.info("项目%s本次发布的机器有：%s" % (sub_project, to_released_hosts))
                # 将project目录名备份成sub_project
                sub_project_web_dir = os.path.join(web_local_dir, date_version, sub_project)
                os.system("rm -rf %s" % sub_project_web_dir)
                sub_project_web_dir = shutil.copytree(new_web_local_dir, sub_project_web_dir)   # dest存在会触发FileExistsError
                # 从DBSubProjects获取远程机器代码根目录、可执行二进制文件名称
                sub_pro_ins = models.DBSubProjects.objects.get(sub_project=sub_project)
                # 远程机器代码目录
                web_remote_base_dir = sub_pro_ins.web_base_dir
                web_remote_dir = os.path.join(web_remote_base_dir, sub_project)
                # 可执行二进制文件名称
                bin_name = sub_pro_ins.bin_name # ln -sf {bin_version} {bin_name}   允许bin_name、sub_project名称不一致
                # 停止服务操作命令
                stop_cmd = 'sh /etc/init.d/stop_dbaccessserver.sh %s' % sub_project
                stop_cmd_show = 'killall -9 %s' % sub_project
                # 软链接操作命令
                link_cmd = 'cd %s;ln -sf %s %s;test -L %s;echo $?' % (web_remote_dir, bin_version, bin_name, bin_name)
                link_cmd_show = 'ln -sf %s %s' % (bin_version, bin_name)
                # 启动服务操作命令
                check_url = models.DBSubProjects.objects.get(sub_project=sub_project).check_url
                start_cmd = 'sh /etc/init.d/start_dbaccessserver.sh %s "%s"' % (sub_project, check_url)
                start_cmd_show = './%s -d' % sub_project

                pool_rsync_result_list = []
                pool_stop_cmd_result_list = []
                pool_link_cmd_result_list = []
                pool_start_cmd_result_list = []
                p = Pool(50)    # 创建进程池，多进程分发文件，停止服务，做软链接
                for host in to_released_hosts:
                    # 分发文件
                    pool_rsync_result = p.apply_async(rsync_distribute,
                                                      args=(sub_project_web_dir, sub_project, host, web_remote_base_dir, exclude_project_file,))
                    # 停止服务
                    pool_stop_cmd_result = p.apply_async(remote_command, args=(host, stop_cmd, 'GBK',))
                    # 软链接
                    pool_link_cmd_result = p.apply_async(remote_command, args=(host, link_cmd, 'GBK',))

                    pool_rsync_result_list.append(pool_rsync_result)
                    pool_stop_cmd_result_list.append(pool_stop_cmd_result)
                    pool_link_cmd_result_list.append(pool_link_cmd_result)
                p.close()
                p.join()

                p2 = Pool(50)   # 创建进程池，多进程启动服务
                for host in web_hosts:
                    # 启动服务
                    pool_start_cmd_result = p2.apply_async(remote_command, args=(host, start_cmd, 'GBK',))

                    pool_start_cmd_result_list.append(pool_start_cmd_result)
                p2.close()
                p2.join()

                rsync_host_result = ""  # 记录分发文件到机器的结果
                rsync_file_list = []  # 子项目文件分发详情
                remote_cmd_result = ''  # 远程执行命令的结果
                for rsync_res, stop_cmd_res, link_cmd_res, start_cmd_res in zip(
                        pool_rsync_result_list,
                        pool_stop_cmd_result_list,
                        pool_link_cmd_result_list,
                        pool_start_cmd_result_list
                ):
                    #
                    rsync_result = rsync_res.get()  # 执行rsync_distribute返回的结果
                    if rsync_result['RC'] == 0:
                        rsync_file_list.append(rsync_result['RESULT'])
                        rsync_host_result += "同步[%s]项目到[%s]机器...成功\n" % (sub_project, rsync_result['HOST'])
                        logger.info(rsync_result['RESULT'])
                        logger.info("同步[%s]项目到[%s]机器...成功" % (sub_project, rsync_result['HOST']))
                    else:
                        rsync_file_list.append("")
                        rsync_host_result += "同步[%s]项目到[%s]机器...失败\n" % (sub_project, rsync_result['HOST'])
                        rsync_host_result = rsync_host_result + rsync_result['RESULT'] + "\n"
                        logger.error("同步[%s]项目到[%s]机器...失败" % (sub_project, rsync_result['HOST']))
                        logger.error(rsync_result['RESULT'])
                    #
                    stop_cmd_result = stop_cmd_res.get()
                    logger.info("停止服务")
                    logger.info(stop_cmd_result)
                    if stop_cmd_result['STDOUT'].strip() == str(0):
                        remote_cmd_result += "%s: %s...执行成功\n" % (stop_cmd_result['HOST'], stop_cmd_show)
                        logger.info("%s: %s...执行成功" % (stop_cmd_result['HOST'], stop_cmd))
                    else:
                        remote_cmd_result += "%s: %s...执行失败...%s\n" % (stop_cmd_result['HOST'], stop_cmd_show, stop_cmd_result['STDERR'])
                        logger.error("%s: %s...执行失败...%s" % (stop_cmd_result['HOST'], stop_cmd, stop_cmd_result['STDERR']))

                    #
                    link_cmd_result = link_cmd_res.get()
                    logger.info("软链接二进制文件")
                    logger.info(link_cmd_result)
                    if link_cmd_result['STDOUT'].strip() == str(0):
                        remote_cmd_result += "%s: %s...执行成功\n" % (link_cmd_result['HOST'], link_cmd_show)
                        logger.info("%s: %s...执行成功" % (link_cmd_result['HOST'], link_cmd))
                    else:
                        remote_cmd_result += "%s: %s...执行失败...%s\n" % (link_cmd_result['HOST'], link_cmd_show, link_cmd_result['STDERR'])
                        logger.error("%s: %s...执行失败...%s" % (link_cmd_result['HOST'], link_cmd, link_cmd_result['STDERR']))

                    #
                    start_cmd_result = start_cmd_res.get()
                    logger.info("启动服务...")
                    logger.info(start_cmd_result)
                    start_code = start_cmd_result['STDOUT'].strip().split("|")[0]
                    start_result = start_cmd_result['STDOUT'].strip()
                    if start_code == str(0):
                        remote_cmd_result += "%s: %s...执行成功\n" % (start_cmd_result['HOST'], start_cmd_show)
                        logger.info("%s: %s...执行成功" % (start_cmd_result['HOST'], start_cmd))
                    else:
                        remote_cmd_result += "%s: %s...执行失败...%s,%s\n" % (start_cmd_result['HOST'], start_cmd_show, start_result, start_cmd_result['STDERR'])
                        logger.error("%s: %s...执行失败...%s" % (start_cmd_result['HOST'], start_cmd, start_result))

                release_sub_project_result[sub_project]['rsync_file_list'] = rsync_file_list
                release_sub_project_result[sub_project]['rsync_host_result'] = rsync_host_result
                release_sub_project_result[sub_project]['remote_cmd_result'] = remote_cmd_result

                # ######################################已发发布机器、日志记录######################################
                # 子项目已发布机器、发布日志写入SubProjectPublishRecords
                try:
                    # 记录发布日志
                    logger.info("日志写入文件")
                    append_release_logs(rsync_file_list[0] + rsync_host_result + remote_cmd_result, sub_project, git_version)
                    # 记录已发布机器
                    sppr, if_created = models.SubProjectPublishRecords.objects.update_or_create(
                        sub_project=sub_project,
                        git_commit=git_version,
                        defaults={
                            "parent_project": project,
                            "publisher": User.objects.get(username=request.user.username).first_name
                        }
                    )
                    if if_created:
                        logger.info("子项目：%s, GitCommit: %s, 首次写入SubProjectPublishRecords" % (sub_project, git_version))
                    # sppr = models.SubProjectPublishRecords.objects.filter(sub_project=sub_project).get(git_commit=git_version)
                    for host in web_hosts:
                        sppr.web_hosts.add(models.DBHosts.objects.get(ip=host))
                    logger.info("更新发布日志、已发布机器...成功")
                except Exception as e:
                    logger.error("更新发布日志、已发布机器...失败，原因：%s" % e)

                # 比对该子项目所有机器是否发布完成
                # 该项目已经发布的机器
                all_released_hosts = []
                query_ins = models.SubProjectPublishRecords.objects.filter(sub_project=sub_project).get(git_commit=git_version)
                query_released_web_hosts_all = query_ins.web_hosts.values_list("ip")
                for host in query_released_web_hosts_all:
                    all_released_hosts.append(host[0])
                if set(all_hosts_of_sub_project) == set(all_released_hosts):
                    logger.info("子项目：%s, 所有机器发布完成" % sub_project)
                    logger.info(all_released_hosts)
                    models.SubProjectPublishRecords.objects.filter(sub_project=sub_project).filter(git_commit=git_version).update(
                        if_finish=True
                    )
                else:
                    logger.warning("子项目：%s, 已发布发布的机器：%s" % (sub_project, all_released_hosts))

        release_sub_project_result = dict(release_sub_project_result)
        if len(sub_projects) == flag:
            return render(request, 'dbaccess/release_error_result.html', locals())
        else:
            return render(request, 'dbaccess/release_result.html', locals())
    

# 子项目已发布列表
@login_required
def db_publishes_list(request, git_commit=None):
    # 允许指定用户访问
    if request.user.username not in allow_dbaccess_user:
        return render(request, 'dbaccess/403.html', {'username': User.objects.get(username=request.user.username).first_name})
    # 展示同一个项目的发布列表
    if git_commit:
        released_sub_pros = models.SubProjectPublishRecords.objects.filter(git_commit=git_commit)
        return render(request, 'dbaccess/publishes_list.html', locals())
    released_sub_pros = models.SubProjectPublishRecords.objects.all()
    return render(request, 'dbaccess/publishes_list.html', locals())


# 子项目未发布的机器
@login_required
def list_hosts(request, sub_project, git_commit, published=None):
    all_hosts = []
    dbsp_res = models.DBSubProjects.objects.get(sub_project=sub_project).web_hosts.values_list("ip")
    for ip in dbsp_res:
        all_hosts.append(ip[0])
    released_hosts = []
    sppr_res = models.SubProjectPublishRecords.objects.filter(sub_project=sub_project).get(git_commit=git_commit).web_hosts.values_list("ip")
    for ip in sppr_res:
        released_hosts.append(ip[0])
    unreleased_hosts = list(set(all_hosts) - set(released_hosts))
    unreleased_hosts.sort()
    if published == "published":
        return render(request, 'dbaccess/published_hosts.html', locals())
    elif published == "unpublished":
        return render(request, 'dbaccess/unpublished_hosts.html', locals())
    else:
        return HttpResponse("请求错误", status=400)
    # return HttpResponse(unreleased_hosts)


# 查看已发布子项目的日志
@login_required
def show_logs(request, sub_project, git_commit):
    log_path = os.path.join(log_base_dir, sub_project, "release_%s.log" % git_commit)
    if not os.path.isfile(log_path):
        content = "没有日志"
    else:
        with open(log_path, 'r') as f:
            content = f.read()
    return render(request, 'dbaccess/show_published_logs.html', locals())


# 查看子项目
@login_required
def show_sub_projects(request, project):
    res = models.DBProjects.objects.get(project=project).sub_project.values_list("sub_project")
    sub_projects = []
    for item in res:
        sub_projects.append(item[0])
    return render(request, 'dbaccess/show_sub_projects.html', locals())
