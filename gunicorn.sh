#/bin/bash
# Name: gunicorn.sh
# Date: Wed Jun 20 11:44:46 CST 2018
# Author: dengchao@ztgame.com
# Description: Manage gunicorn [start|stop|restart|status]

# 基本配置
conf=gunicorn_conf.py
project=giant_autoops
wsgi=${project}.wsgi
base_dir=/home/frank/project/$project
pid_file=${base_dir}/gunicorn.pid

# 颜色输出
print_red(){ echo -e "\033[;31m$1 \033[0m";}
show_red(){ echo -e "\033[5;31m$1 \033[0m";}
print_green(){ echo -e "\033[;32m$1 \033[0m";}
show_green(){ echo -e "\033[5;32m$1 \033[0m";}
print_yellow(){ echo -e "\033[;33m$1 \033[0m";}

function num_process() {
    process=$(ps -ef | grep "\-c gunicorn_conf.py" | grep -v grep | wc -l)
}

function start() {
    if [ -e $pid_file ];then
        print_yellow "gunicorn实例正在运行[`cat ${pid_file}`]"
    else
        print_green "正在启动gunicorn实例..."
        cd ${base_dir}/$project/
        gunicorn $wsgi -c $conf >& /dev/null
        sleep 1
        num_process
        if [ -e $pid_file -a $process -gt 3 ];then
            show_green "gunicorn实例启动成功[`cat ${pid_file}`]"
        else
            show_red "gunicorn实例启动失败"
        fi
    fi
}

function stop(){
    if [ -e $pid_file ];then
        print_green "正在停止gunicorn实例...[`cat ${pid_file}`]"
        kill -3 `cat ${pid_file}`
        sleep 1
        num_process
        if [ -e $pid_file -o $process -gt 0 ];then
            show_red "gunicorn实例停止失败"
        else
            show_green "gunicorn实例停止成功"
        fi
    else
        print_yellow "gunicorn实例已停止"
    fi
}

function status(){
    if [ -e $pid_file ];then
        print_green "gunicorn实例运行状态[`cat ${pid_file}`]"
    else
        print_yellow "gunicorn实例停止状态"
    fi
}

function reload(){
    gunicorn --reload $wsgi -c $conf
}

function help(){
    print_green "Usage: gunicorn [start|stop|restart|status|reload]"
}

if [ -z $1 ];then
    help
    exit 1
fi

option=$1
case $option in
start)
    start
;;
stop)
    stop
;;
restart)
    if [ -e $pid_file ];then
        stop
        start
    else
        start
    fi
;;
reload)
    reload
;;
status)
    status
;;
*)
    help
;;
esac
