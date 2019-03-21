from django.shortcuts import render, redirect
from django.shortcuts import get_object_or_404
from django.http import HttpResponse, JsonResponse
from django.http import HttpResponseRedirect
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from django.core.mail import send_mail
from django.contrib.auth.models import User
from django.contrib import messages
from django.template import loader

from assets.models import Asset
from assets.models import Project
from assets.models import IDC
from gpublish import models
from giant_autoops.settings import BASE_DIR
from giant_autoops.settings import LOGGING
from gpublish.tools import rsync_distribute
from gpublish.tools import allow_user_list
from gpublish.tools import allow_review_user
from gpublish.task import sendemail

import json
import datetime
import logging
import os
import sys
import traceback
import subprocess
from multiprocessing import Process
from multiprocessing import Pool
from git import Repo
from collections import defaultdict

# Create your views here.
logger = logging.getLogger("gpublish")
log_file = LOGGING['handlers']['gpublish']['filename']


@login_required
def test_update(request):
    if request.method == "GET":
        project_set = Project.objects.values_list("name", "cn_name")
        project_list = []
        for item in project_set:
            project_list.append({
                "pro_name": item[0],
                "cn_name": item[1],
            })
        return render(request, "gpublish/test_update.html", locals())

    if request.method == "POST":
        test_project = request.POST.get("test_project")
        test_version = request.POST.get("test_version")[0:25]
        test_notes = request.POST.get("test_notes")

        # 获取 git_url、 web_path
        git_url = Project.objects.values_list("git_url").filter(name=test_project)[0][0]
        web_path = Project.objects.values_list("web_path").filter(name=test_project)[0][0]

        # 获取测试机器
        servers_test = []
        server_test = Project.objects.values_list("test_ip").filter(name=test_project)[0][0]
        servers_test.append(server_test)
        html = """
        project: %s<br>
        version: %s<br>
        notes: %s<br>
        git_url: %s<br>
        web_path: %s<br>
        server: %s
        """ % (test_project, test_version, test_notes, git_url, web_path, server_test)
        # return HttpResponse(html)

        # 目录设置
        web_base_dir = "/data/giant/webdir/test_project"
        if not os.path.isdir(web_base_dir):
            os.makedirs(web_base_dir, mode=0o755)
        #
        exclude_dir = os.path.join(web_base_dir, 'exclude')
        if not os.path.isdir(exclude_dir):
            os.makedirs(exclude_dir, mode=0o755)
            logger.info("创建%s项目%s目录" % (test_project, exclude_dir))
        #
        web_dir = os.path.join(web_base_dir, test_project)
        #
        exclude_project_file = os.path.join(exclude_dir, test_project)
        if not os.path.isfile(exclude_project_file):
            with open(exclude_project_file, 'a') as f:
                f.write(".git\n")
                f.write(".svn\n")
            logger.info("创建%s项目exclude文件%s" % (test_project, exclude_project_file))
        #
        remote_web_dir = web_path

        # 拉取代码
        git_data = git_operation(test_project, test_version, git_url, web_base_dir)
        if not git_data['status']:
            data = git_data['git_all_logs']
            return render(request, "gpublish/test_result.html", locals())

        # 分发到机器
        rsync_result = "开始分发到测试机器...\n"
        logger.info("开始分发到测试机器...\n")
        for server in servers_test:
            rsync_output = rsync_distribute(web_dir, test_project, server, remote_web_dir, exclude_project_file)
            if rsync_output['rc'] == 0:
                rsync_result = rsync_result + rsync_output['result'] + "\n"
                rsync_result += "同步[%s]代码到[%s]机器...成功\n" % (test_project, rsync_output['server'])
                logger.info(rsync_output['result'])
                logger.info("同步[%s]代码到[%s]机器...成功" % (test_project, rsync_output['server']))
            else:
                rsync_result += "同步[%s]代码到[%s]机器...失败\n" % (test_project, rsync_output['server'])
                rsync_result = rsync_result + rsync_output['result'] + "\n"
                logger.error("同步[%s]代码到[%s]机器...失败" % (test_project, rsync_output['server']))
                logger.error(rsync_output['result'])
        data = git_data['git_head'] + rsync_result
        servers_str = ",".join(servers_test)

        # 获取测试机器的机房
        pro = Project.objects.get(name=test_project)
        try:
            test_idc = pro.asset_set.values_list("idc__name").filter(private_ip1=servers_test[0])[0][0]
        except:
            test_idc = ""

        # 测试发布记录写入文件
        test_update_file = "%s_%s" % (test_project, test_version)
        test_update_dir = os.path.join(web_base_dir, 'logs')
        if not os.path.isdir(test_update_dir):
            os.makedirs(test_update_dir, mode=0o755)
        path_test_update_file = os.path.join(test_update_dir, test_update_file)
        with open(path_test_update_file, 'wb') as f:
            f.write(git_data["git_all_logs"].encode("utf-8"))
            f.write(rsync_result.encode("utf-8"))
            f.write(test_idc.encode("utf-8"))
            f.write("\n".encode("utf-8"))
        return render(request, "gpublish/test_result.html", locals())


@login_required
def submit_release(request):
    # 开发提交的发布项目录入数据库
    if request.method == "GET":
        # 列出所有项目
        project_set = Project.objects.values_list("alias_name", "cn_name")
        project_list = []
        for item in project_set:
            project_list.append({
                "pro_name": item[0],
                "cn_name": item[1],
            })
        return render(request, "gpublish/submit_release.html", locals())

    if request.method == "POST":
        # 获取提交的项目名称、版本号、版本记录
        s_project = request.POST.get("DeployProject", None)
        s_idc = request.POST.get("DeployRoom", None)
        s_version = request.POST.get("DeployVersion", None)[0:25]
        s_notes = request.POST.get("DeployNotes", None)

        # 根据项目显示名称得到项目代码名称
        pro_name = Project.objects.get(alias_name=s_project).name

        # 确保同一个项目版本号唯一性
        exist_version_set = models.MarkRelease.objects.values_list("m_version").filter(m_project=pro_name)
        if len(exist_version_set) > 0:
            exist_version_list = []
            for ev in exist_version_set:
                exist_version_list.append(ev[0])
            if s_version in exist_version_list:
                data = "此版本[%s]已经存在\n如需发版，请到发布记录执行【全量回滚】操作\n" % s_version
                url_publish_list = reverse("gpublish:publish_list", args=(pro_name,))
                return render(request, "gpublish/submit_release_result.html", locals())

        # 获取 git_url、 web_path
        git_url = Project.objects.values_list("git_url").filter(name=pro_name)[0][0]
        web_path = Project.objects.values_list("web_path").filter(name=pro_name)[0][0]

        # 录入数据库
        insert_r = models.MarkRelease(
            m_project=pro_name,
            m_version=s_version,
            m_notes=s_notes,
            git_url=git_url,
            web_path=web_path,
            author=request.user.username
        )
        insert_r.save()

        # 发邮件通知测试负责人
        subject = "[请测试审核...] 项目：%s Git版本：%s" % (s_project, s_version)
        url = request.get_host() + reverse("gpublish:publish_list", args=(pro_name,))
        message = """测试审核
        审核项目：%s
        审核Git版本：%s
        测试更新功能：%s
        请访问 %s 测试审核提交审核批注""" % (s_project, s_version, s_notes, url)
        from_email = "GiantAutoOps发布系统 <GiantAutoOps@ztgame.com>"
        recipient_list = []
        test_email_set = User.objects.values_list("email").filter(last_name="测试")  # 获取测试人员邮箱地址
        for test_email in test_email_set:
            recipient_list.append(test_email[0])
        recipient_list.sort()
        # recipient_list = ["dengchao@ztgame.com", ]  ### 测试
        html_message = loader.render_to_string("email/notice_tester.html", {'project': s_project,
                                                                            'version': s_version,
                                                                            'comments': s_notes,
                                                                            'url': url})
        try:
            logger.info("发邮件通知%s" % ','.join(recipient_list))
            logger.info(message)
            # send_mail(subject, message, from_email,recipient_list, html_message=html_message)
            sendemail.delay(subject, message, from_email, recipient_list, html_message=html_message)
            logger.info("发邮件通知测试负责人...成功")
        except Exception as e:
            logger.error("发邮件通知测试负责人...失败，原因：%s" % e)
        return HttpResponseRedirect(reverse("gpublish:publish_list", args=(pro_name,)))


@login_required
def test_review(request, project, version):
    if request.user.username not in allow_review_user:
        return render(request, "gpublish/403.html", {"username": request.user.username})
    if request.method == "GET":
        if_test = models.MarkRelease.objects.values_list("if_test").filter(m_project=project).filter(m_version=version)[0][0]
        if not if_test:
            review_ins = models.MarkRelease.objects.filter(m_project=project).get(m_version=version)
            return render(request, "gpublish/test_review.html", locals())

    if request.method == "POST":
        review_notes = request.POST.get("review_notes", None)
        publish_notes = request.POST.get("publish_notes", None)
        review_project = request.POST.get("check_project", None)
        review_version = request.POST.get("check_version", None)
        # 审核数据入数据库
        m_version_ins = models.MarkRelease.objects.filter(m_project=review_project).get(m_version=review_version)
        insert_review = models.TestRelease(
            test_version=m_version_ins,
            test_name=request.user.username,
            test_comment=review_notes
        )
        insert_review.save()
        # 更改审核状态
        try:
            models.MarkRelease.objects.filter(m_project=review_project).filter(m_version=review_version).update(if_test=True)
            logger.info("测试状态更改为已审核！")
        except Exception as e:
            logger.error("测试状态更改...失败，原因：%s" % e)

        # 发邮件通知运维负责人
        subject = "[请线上发布...] 项目：%s Git版本：%s" % (review_project, review_version)
        url = request.get_host() + reverse("gpublish:publish_list", args=(review_project,))
        message = """线上发布
        发布项目：%s
        发布Git版本：%s
        更新功能：%s
        审核批注：%s
        请访问 %s 线上发布执行发布任务""" % (review_project, review_version, publish_notes, review_notes, url)
        from_email = "GiantAutoOps发布系统 <GiantAutoOps@ztgame.com>"
        recipient_list = []
        pro_ins = Project.objects.get(name=review_project)
        # 获取相关开发人员邮箱
        for dev in pro_ins.developer.all():
            recipient_list.append(dev.email)
        # 获取相关运维人员邮箱
        for op in pro_ins.operator.all():
            recipient_list.append(op.email)
        recipient_list.sort()  # 按字母顺序排列
        # recipient_list = ["dengchao@ztgame.com", ]  ### 测试
        html_message = loader.render_to_string("email/notice_operator.html", {'project': review_project,
                                                                              'version': review_version,
                                                                              'comments': review_notes,
                                                                              'publish_notes': publish_notes,
                                                                              'url': url})
        try:
            logger.info("发邮件通知%s" % ",".join(recipient_list))
            logger.info(message)
            # send_mail(subject, message, from_email, recipient_list, html_message=html_message)
            sendemail.delay(subject, message, from_email, recipient_list, html_message=html_message)
            logger.info("发邮件通知运维负责人...成功")
        except Exception as e:
            logger.error("发邮件通知运维负责人...失败，原因：%s" % e)

        return HttpResponseRedirect(reverse("gpublish:publish_list", args=(review_project,)))


def get_review_data(request, version):
    review_ins = models.TestRelease.objects.get(test_version__m_version__exact=version)
    test_user = review_ins.test_name
    test_time = review_ins.test_time.strftime("%Y-%m-%d %H:%M:%S")
    test_notes = review_ins.test_comment
    data = {
        "user": test_user,
        "time": test_time,
        "comment": test_notes
    }
    return HttpResponse(json.dumps(data))


@login_required
def show_idc(request, project):
    # 根据选中的项目列出其所在的所有机房
    if request.method == "GET":
        pro = Project.objects.get(name=project)
        idc_list = []
        raws_idc = pro.asset_set.values_list("idc__name").distinct()
        for idc in raws_idc:
            idc_list.append(idc[0])
        idc_json_data = json.dumps({'idc_list': idc_list})
        return HttpResponse(idc_json_data)


@login_required
def publish_list(request, project=None):
    # 待发布以及已发布列表
    if not project:
        if request.user.username not in allow_user_list:
            return render(request, "gpublish/403.html", {"username": request.user.username})

        publishs = models.MarkRelease.objects.all()
        return render(request, 'gpublish/publish_list.html', locals())

    publishs = models.MarkRelease.objects.filter(m_project=project)
    return render(request, "gpublish/publish_list.html", locals())


@login_required
def show_sec_logs(request, project, version):
    time_set = models.MarkRelease.objects.values_list("m_time").filter(m_version=version).filter(m_project=project)
    dt_stamp = time_set[0][0].strftime("%Y%m%d%H%M%S")
    sec_logs_dir = "/data/giant/webdir/online_project/logs"
    logs_file = "%s_%s_%s" % (project, version, dt_stamp)
    logs_path = os.path.join(sec_logs_dir, logs_file)
    try:
        with open(logs_path, 'r') as f:
            data = f.read()
    except FileNotFoundError:
        data = "没有日志！"
    return HttpResponse(data)


@login_required
def show_all_logs(request, project, version):
    history_logs = models.MarkRelease.objects.values_list("logs").filter(m_version=version).filter(m_project=project)[0][0]
    return HttpResponse(history_logs)


@login_required
def partial_release(request, update_id):
    if request.user.username not in allow_user_list:
        return render(request, "gpublish/403.html", {"username": request.user.username})
    referer = request.META.get("HTTP_REFERER")
    if request.method == "GET":
        if referer and "/gpublish/publish_list" in referer:
            publish = get_object_or_404(models.MarkRelease, pk=update_id)
            flag = "g_huidu"
            return render(request, "gpublish/partial_release.html", locals())
        else:
            return render(request, "gpublish/404.html", {'referer': referer})

    if request.method == "POST":
        sec_project = request.POST.get("sec_project")
        sec_version = request.POST.get("sec_version")[0:25]
        m_time = request.POST.get("m_time")
        git_url = Project.objects.values_list("git_url").filter(name=sec_project)[0][0]
        remote_web_dir = Project.objects.values_list("web_path").filter(name=sec_project)[0][0]

        # 获取线上灰度机器
        servers_section = []
        server_section = Project.objects.values_list("section_ip").filter(name=sec_project)[0][0]
        servers_section.extend(server_section.split(","))
        servers_section.sort()

        # 目录设置
        web_base_dir = "/data/giant/webdir/online_project"
        if not os.path.isdir(web_base_dir):
            os.makedirs(web_base_dir, mode=0o755)
        #
        exclude_dir = os.path.join(web_base_dir, 'exclude')
        if not os.path.isdir(exclude_dir):
            os.makedirs(exclude_dir, mode=0o755)
            logger.info("创建%s项目%s目录" % (sec_project, exclude_dir))
        #
        web_dir = os.path.join(web_base_dir, sec_project)
        #
        exclude_project_file = os.path.join(exclude_dir, sec_project)
        if not os.path.isfile(exclude_project_file):
            with open(exclude_project_file, 'a') as f:
                f.write(".git\n")
                f.write(".svn\n")
                f.write(".gitignore\n")
            logger.info("创建%s项目exclude文件%s" % (sec_project, exclude_project_file))

        # 拉取代码
        git_data = git_operation(sec_project, sec_version, git_url, web_base_dir)
        if not git_data['status']:
            data = git_data['git_all_logs']
            return render(request, "gpublish/partial_release_result.html", locals())

        # 灰度发布
        hint = "开始分发到灰度机器...\n"
        logger.info("开始分发到灰度机器...\n")
        rsync_data = ""
        p = Pool(10)
        pool_result_list = []
        servers_str = ""  # 传送给模板
        for server in servers_section:
            servers_str = servers_str + server + "    "
            pool_result = p.apply_async(rsync_distribute,
                                        args=(web_dir, sec_project, server, remote_web_dir, exclude_project_file,))
            pool_result_list.append(pool_result)
        p.close()
        p.join()
        # 存入代码分发明细
        rsync_result_list = []
        for res in pool_result_list:
            rsync_result = res.get()
            if rsync_result['rc'] == 0:
                rsync_result_list.append(rsync_result['result'])  # 只要一次代码分发日志
                # rsync_data = rsync_data + "%s" % rsync_result['result'] + "\n"
                rsync_data += "同步[%s]项目到[%s]机器...成功\n" % (sec_project, rsync_result['server'])
                logger.info(rsync_result['result'])
                logger.info("同步[%s]项目到[%s]机器...成功" % (sec_project, rsync_result['server']))
            else:
                rsync_result_list.append("")
                rsync_data += "同步[%s]项目到[%s]机器...失败\n" % (sec_project, rsync_result['server'])
                rsync_data = rsync_data + rsync_result['result'] + "\n"
                logger.error("同步[%s]项目到[%s]机器...失败" % (sec_project, rsync_result['server']))
                logger.error(rsync_result['result'])

        # m_time时间格式转换
        dt = datetime.datetime.strptime(m_time, "%Y年%m月%d日 %H:%M:%S")
        post_time = dt.strftime("%Y-%m-%d %H:%M:%S")

        # 状态改为已发布
        if "失败" not in rsync_result:
            try:
                models.MarkRelease.objects.filter(m_version=sec_version).filter(m_project=sec_project).update(if_section=1)
                models.MarkRelease.objects.filter(m_version=sec_version).filter(m_project=sec_project).update(
                    sec_publisher=request.user.username)
                logger.info("灰度状态更改已灰度...成功")
            except Exception as e:
                logger.error("灰度状态更改已灰度...失败，原因：%s" % e)

        # 灰度发布记录写入文件
        sec_update_file = "%s_%s_%s" % (sec_project, sec_version, dt.strftime("%Y%m%d%H%M%S"))
        sec_update_dir = os.path.join(web_base_dir, 'logs')
        if not os.path.isdir(sec_update_dir):
            os.makedirs(sec_update_dir, mode=0o755)
        path_sec_update_file = os.path.join(sec_update_dir, sec_update_file)
        with open(path_sec_update_file, 'wb') as f:  # encode("str")
            f.write(git_data["git_all_logs"].encode("utf-8"))  # 将字符串转换成bytes类型
            f.write(rsync_result_list[0].encode("utf-8"))
            f.write(rsync_data.encode("utf-8"))  # 将bytes类型转换成字符串类型
            f.write("\n".encode("utf-8"))

        # 灰度发布结果邮件通知
        subject = "[线上灰度发布完成...] 项目：%s Git版本：%s" % (sec_project, sec_version)
        publish_notes = models.MarkRelease.objects.values_list("m_notes").filter(
            m_version=sec_version).filter(
            m_project=sec_project)[0][0]
        review_notes = models.TestRelease.objects.values_list("test_comment").filter(
            test_version__m_version=sec_version).filter(
            test_version__m_project=sec_project)[0][0]
        message = """线上发布
        发布项目：%s
        发布Git版本：%s
        更新功能：%s
        审核批注：%s
        灰度机器：%s""" % (sec_project, sec_version, publish_notes, review_notes, servers_section)
        from_email = "GiantAutoOps发布系统 <GiantAutoOps@ztgame.com>"
        recipient_list = ['lvchen@ztgame.com', 'zhangronghua@ztgame.com', ]
        pro_ins = Project.objects.get(name=sec_project)
        # 获取相关开发人员邮箱
        for dev in pro_ins.developer.all():
            recipient_list.append(dev.email)
        # 获取相关运维人员邮箱
        for op in pro_ins.operator.all():
            recipient_list.append(op.email)
        recipient_list.sort()  # 按字母顺序排列
        # recipient_list = ["dengchao@ztgame.com", ]  ### 测试
        html_message = loader.render_to_string("email/publish_done.html", {'project': sec_project,
                                                                           'version': sec_version,
                                                                           'comments': review_notes,
                                                                           'publish_notes': publish_notes,
                                                                           'servers': servers_section})
        try:
            logger.info("发邮件通知%s" % ",".join(recipient_list))
            logger.info(message)
            # send_mail(subject, message, from_email, recipient_list, html_message=html_message)
            sendemail.delay(subject, message, from_email, recipient_list, html_message=html_message)
            logger.info("发邮件通知运维负责人...成功")
        except Exception as e:
            logger.error("发邮件通知运维负责人...失败，原因：%s" % e)

        data1 = git_data['git_head']
        data2 = hint
        data3 = rsync_result_list[0]
        data4 = rsync_data
        data = git_data['git_head'] + hint + rsync_result_list[0] + rsync_data
        return render(request, "gpublish/partial_release_result.html", locals())


@login_required
def full_release(request, update_id):
    if request.user.username not in allow_user_list:
        return render(request, "gpublish/403.html", {"username": request.user.username})
    referer = request.META.get('HTTP_REFERER')
    if request.method == "GET":
        if referer and "/gpublish/publish_list" in referer:
            publish = get_object_or_404(models.MarkRelease, pk=update_id)
            return render(request, "gpublish/full_release.html", locals())
        else:
            return render(request, "gpublish/404.html", {'referer': referer})

    if request.method == "POST":
        do_project = request.POST.get("do_project")
        do_version = request.POST.get("do_version")
        m_time = request.POST.get("m_time")
        git_url = Project.objects.values_list("git_url").filter(name=do_project)[0][0]
        web_path = Project.objects.values_list("web_path").filter(name=do_project)[0][0]

        # 获取线上机器列表
        servers_online = []
        pro = Project.objects.get(name=do_project)
        ip_set = pro.asset_set.values_list("private_ip1")
        for ip in ip_set:
            servers_online.append(ip[0])
        servers_online.sort()

        # 目录设置
        web_base_dir = "/data/giant/webdir/online_project"
        if not os.path.isdir(web_base_dir):
            os.makedirs(web_base_dir, mode=0o755)
        #
        exclude_dir = os.path.join(web_base_dir, 'exclude')
        if not os.path.isdir(exclude_dir):
            os.makedirs(exclude_dir, mode=0o755)
            logger.info("创建%s项目%s目录" % (do_project, exclude_dir))
        #
        web_dir = os.path.join(web_base_dir, do_project)
        #
        exclude_project_file = os.path.join(exclude_dir, do_project)
        if not os.path.isfile(exclude_project_file):
            with open(exclude_project_file, 'a') as f:
                f.write(".git\n")
                f.write(".svn\n")
                f.write(".gitignore\n")
            logger.info("创建%s项目exclude文件%s" % (do_project, exclude_project_file))
        #
        remote_web_dir = web_path

        # 拉取代码
        git_data = git_operation(do_project, do_version, git_url, web_base_dir)
        if not git_data['status']:
            data1 = git_data['git_all_logs']
            return render(request, "gpublish/full_release_result.html", locals())

        # 线上发布
        hint = "开始分发到线上机器...\n"
        logger.info("开始分发到线上机器...\n")
        rsync_data = ""
        p = Pool(50)
        pool_result_list = []
        for server in servers_online:
            pool_result = p.apply_async(rsync_distribute,
                                        args=(web_dir, do_project, server, remote_web_dir, exclude_project_file,))
            pool_result_list.append(pool_result)
        p.close()
        p.join()
        rsync_result_list = []
        for res in pool_result_list:
            rsync_result = res.get()
            if rsync_result['rc'] == 0:
                rsync_result_list.append(rsync_result['result'])
                # rsync_data = rsync_data + "%s" % rsync_result['result'] + "\n"
                rsync_data += "同步[%s]项目到[%s]机器...成功\n" % (do_project, rsync_result['server'])
                logger.info(rsync_result['result'])
                logger.info("同步[%s]项目到[%s]机器...成功" % (do_project, rsync_result['server']))
            else:
                rsync_result_list.append("")
                rsync_data += "同步[%s]项目到[%s]机器...失败\n" % (do_project, rsync_result['server'])
                rsync_data = rsync_data + rsync_result['result'] + "\n"
                logger.error("同步[%s]项目到[%s]机器...失败" % (do_project, rsync_result['server']))
                logger.error(rsync_result['result'])

        # m_time时间格式转换
        dt = datetime.datetime.strptime(m_time, "%Y年%m月%d日 %H:%M:%S")
        post_time = dt.strftime("%Y-%m-%d %H:%M:%S")

        # 整个发布日志入库，用于查看日志
        try:
            history_log = git_data['git_all_logs'] + rsync_result_list[0] + rsync_data
            rel = models.MarkRelease.objects.filter(m_version=do_version).filter(m_project=do_project).first()
            rel.logs = history_log
            rel.save()
            logger.info("发布日志录入数据库...成功")
        except Exception as e:
            logger.error("发布日志录入数据库...失败，原因：%s" % e)

        # 状态改为已发布
        if "失败" not in rsync_data:
            try:
                models.MarkRelease.objects.filter(m_version=do_version).filter(m_project=do_project).update(if_online=1)
                models.MarkRelease.objects.filter(m_version=do_version).filter(m_project=do_project).update(
                    full_publisher=request.user.username)
                logger.info("发布状态更改...成功")
            except Exception as e:
                logger.error("发布状态更改...失败，原因：%s" % e)

        # 全量发布结果邮件通知
        subject = "[线上全量发布完成...] 项目：%s Git版本：%s" % (do_project, do_version)
        publish_notes = models.MarkRelease.objects.values_list("m_notes").filter(
            m_version=do_version).filter(
            m_project=do_project)[0][0]
        review_notes = \
        models.TestRelease.objects.values_list("test_comment").filter(
            test_version__m_version=do_version).filter(
            test_version__m_project=do_project)[0][0]
        message = """线上发布
        发布项目：%s
        发布Git版本：%s
        更新功能：%s
        审核批注：%s
        全量机器：%s""" % (do_project, do_version, publish_notes, review_notes, servers_online)
        from_email = "GiantAutoOps发布系统 <GiantAutoOps@ztgame.com>"
        recipient_list = ['lvchen@ztgame.com', 'zhangronghua@ztgame.com', ]
        pro_ins = Project.objects.get(name=do_project)
        # 获取相关开发人员邮箱
        for dev in pro_ins.developer.all():
            recipient_list.append(dev.email)
        # 获取相关运维人员邮箱
        for op in pro_ins.operator.all():
            recipient_list.append(op.email)
        recipient_list.sort()  # 按字母顺序排列
        # recipient_list = ["dengchao@ztgame.com", ]  ### 测试
        html_message = loader.render_to_string("email/publish_done.html", {'project': do_project,
                                                                           'version': do_version,
                                                                           'comments': review_notes,
                                                                           'publish_notes': publish_notes,
                                                                           'servers': servers_online})
        try:
            logger.info("发邮件通知%s" % ",".join(recipient_list))
            logger.info(message)
            # send_mail(subject, message, from_email, recipient_list, html_message=html_message)
            sendemail.delay(subject, message, from_email, recipient_list, html_message=html_message)
            logger.info("发邮件通知运维负责人...成功")
        except Exception as e:
            logger.error("发邮件通知运维负责人...失败，原因：%s" % e)

        data1 = git_data['git_head']
        data2 = hint
        data3 = rsync_result_list[0]
        data4 = rsync_data
        data = git_data['git_head'] + hint + rsync_result_list[0] + rsync_data
        return render(request, "gpublish/full_release_result.html", locals())


def git_operation(project, version, git_url, web_base_dir):
    logger.info("这是分割线".center(30, "#"))
    git_all_logs = ""  # git操作所有记录
    git_head = ""  # 记录更新HEAD
    # 已经存在的项目
    project_list = os.listdir(web_base_dir)
    # 项目代码目录
    web_dir = os.path.join(web_base_dir, project)
    # 获取项目分支名称
    git_branch = Project.objects.get(name=project).git_branch

    if project not in project_list:
        # 项目第一次更新
        try:
            # git clone
            git_all_logs += "执行git clone操作\n"
            logger.info("执行git clone操作")
            logger.info("项目所在分支：%s" % git_branch)
            Repo.clone_from(git_url, web_dir, branch=git_branch)

            # git reset --hard <version>
            repo = Repo(web_dir)
            git_all_logs += "执行git reset操作\n"
            logger.info("执行git reset操作")
            return_reset_data = repo.git.reset("--hard", version)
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
        # git reset --hard <version>
        repo = Repo(web_dir)
        if repo.is_dirty():
            repo.git.reset("--hard", "--quiet")
            git_all_logs += "HEAD 已恢复到当前版本\n"
            logger.info("HEAD 已恢复到当前版本")
        try:
            git_all_logs += "执行git pull操作\n"
            logger.info("执行git pull操作")
            return_pull_data = repo.git.pull()
            logger.info(return_pull_data)
            git_all_logs += return_pull_data
            git_all_logs += "\n"
            git_all_logs += "执行git reset操作\n"
            logger.info("执行git reset操作")
            return_reset_data = repo.git.reset("--hard", version)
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

    # 记录版本号
    version_path = os.path.join(web_dir, "GVersion.txt")
    logger.info("版本号写入GVersion.txt")
    with open(version_path, "w") as f:
        f.write(version)
        f.write("\n")

    if project in ["PAY_V4", "mpayq_new", ]:
        res_chown = subprocess.Popen("chown -R ptweb. %s" % web_dir, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                     shell=True)
        res_chmod = subprocess.Popen("chmod -R 0775 %s" % web_dir, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                     shell=True)
        if res_chown.wait() == 0 and res_chmod.wait() == 0:
            logger.info("%s目录的权限修改为ptweb[0775]...成功" % web_dir)
        else:
            logger.error("%s目录的权限修改为ptweb[0775]...失败" % web_dir)
            logger.error(res_chown.stderr.read().decode())
            logger.error(res_chmod.stderr.read().decode())
    else:
        res_chown = subprocess.Popen("chown -R ptweb. %s" % web_dir, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                     shell=True)
        if res_chown.wait() == 0:
            logger.info("%s目录的权限修改为ptweb...成功" % web_dir)
        else:
            logger.error("%s目录的权限修改为ptweb...失败" % web_dir)
            logger.error(res_chown.stdout.read().decode())

    return {'git_all_logs': git_all_logs, 'git_head': git_head, 'status': status}


@login_required
def project_list(request):
    pro_infos = Project.objects.all()
    return render(request, 'gpublish/project_list.html', locals())


@login_required
def apply_release(request):
    if request.user.username not in allow_user_list:
        return render(request, "gpublish/403.html", {"username": request.user.username})
    if request.method == "GET":
        user_all = User.objects.all()
        asset_all = Asset.objects.all()
        # 将主机IP按机房分类
        idc_ip = defaultdict(list)
        for asset in asset_all:
            idc_ip[asset.idc.name].append(asset.private_ip1)
        idc_ip = dict(idc_ip)
        return render(request, 'gpublish/apply_release.html', locals())

    if request.method == "POST":
        project_show = request.POST.get('apply_show_project')
        project_desc = request.POST.get('apply_project_desc')
        base_dir = request.POST.get('apply_web_base_dir')
        web_dir_name = request.POST.get('apply_web_project')
        git_url = request.POST.get('apply_git_url')
        git_branch = request.POST.get('apply_git_branch')
        domain_port = request.POST.get('apply_domain')
        test_host = request.POST.get('apply_test_host')
        part_hosts = request.POST.getlist('apply_part_hosts')
        operator_list = request.POST.getlist('apply_operator')
        developer_list = request.POST.getlist('apply_developer')

        logger.info(locals())
        
        if domain_port and ":" in domain_port:
            domain_name = domain_port.split(":")[0]
            port = domain_port.split(":")[1]
        elif domain_port:
            domain_name = domain_port
            port = None
        else:
            domain_name = None
            port = None

        try:
            pro_ins, if_created = Project.objects.update_or_create(
                name=web_dir_name,
                defaults={
                    "name": web_dir_name,
                    "alias_name": project_show,
                    "cn_name": project_desc,
                    "git_url": git_url,
                    "git_branch": git_branch,
                    "web_path": base_dir,
                    "domain_name": domain_name,
                    "port": port,
                    "test_ip": test_host,
                    "section_ip": ",".join(part_hosts),
                    "comment": "、".join(operator_list)
                }
            )
            if if_created:
                for operator in operator_list:
                    user_ins = User.objects.get(first_name=operator)
                    pro_ins.operator.add(user_ins)
                for developer in developer_list:
                    user_ins = User.objects.get(first_name=developer)
                    pro_ins.developer.add(user_ins)
                msg = "申请项目%s成功" % web_dir_name
                logger.info("[申请发布系统]-%s" % msg)
            else:
                msg = "更新项目%s成功" % web_dir_name
                logger.info("[申请发布系统]-%s" % msg)

            # 发邮件通知
            apply_ins = User.objects.get(username=request.user.username)
            apply_user = apply_ins.first_name
            apply_email = apply_ins.email
            subject = "发布系统申请-%s" % msg
            message = """
            项目名称：%s,
            项目简介：%s,
            显示名称：%s,
            git_url: %s,
            git_branch: %s,
            项目根目录：%s,
            申请人：%s
            """ % (web_dir_name, project_desc, project_show,git_url, git_branch, base_dir, apply_user)
            from_email = "GiantAutoOps发布系统 <GiantAutoOps@ztgame.com>"
            if request.user.username == 'dengchao':
                recipient_list = [apply_email, ]
            else:
                recipient_list = ['dengchao@ztgame.com', apply_email]
            html_message = loader.render_to_string('email/apply_release.html', locals())
            logger.info("发邮件通知%s" % ",".join(recipient_list))
            logger.info(message)
            sendemail.delay(subject, message, from_email, recipient_list, html_message=html_message)

            messages.add_message(request, messages.INFO, msg)
            return redirect(reverse('gpublish:apply_release'))

        except:
            traceback.print_exc(file=open(log_file, 'a+'))
            msg = "发生异常，请联系管理员"
            logger.error("[申请发布系统]-%s" % msg)
            messages.add_message(request, messages.ERROR, msg)
            return redirect(reverse('gpublish:apply_release'))
