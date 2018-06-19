#!/bin/bash
# 

ini_file=uwsgi.ini
project=giant_autoops
base_dir=/home/frank/project/$project
pid_file=$base_dir/uwsgi.pid
stat_file=$base_dir/uwsgi.status
alias uwsgi='/home/frank/project/giant_autoops/bin/uwsgi'

print_red(){ echo -e "\033[;31m$1 \033[0m";}
show_red(){ echo -e "\033[5;31m$1 \033[0m";}
print_green(){ echo -e "\033[;32m$1 \033[0m";}
show_green(){ echo -e "\033[5;32m$1 \033[0m";}
print_yellow(){ echo -e "\033[;33m$1 \033[0m";}

function start(){
    if [ -e $pid_file ];then
        print_yellow "uwsgi实例正在运行"
    else
        print_green "正在启动uwsgi实例..."
        cd ${base_dir}/$project/
        uwsgi --ini ${ini_file} >& /dev/null
        sleep 2
        if [ -e $pid_file ];then
            show_green "uwsgi实例启动成功"
        else
            show_red "uwsgi实例启动失败"
        fi
    fi
}

function stop(){
    if [ -e $pid_file ];then
        print_green "正在停止uwsgi实例..."
        uwsgi --stop ${pid_file}
        sleep 2
        if [ -e $pid_file ];then
            show_red "uwsgi实例停止失败"
        else
            show_green "uwsgi实例停止成功"
        fi
    else
        print_yellow "uwsgi实例已停止"
    fi
}

function status(){
    if [ -e $pid_file ];then
        print_green "uwsgi实例运行状态"
    else
        print_green "uwsgi实例停止状态"
    fi
}

function reload(){
    uwsgi --reload ${pid_file}
}

function help(){
    print_green "Usage: uwsgi [start|stop|restart|status|reload]"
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
