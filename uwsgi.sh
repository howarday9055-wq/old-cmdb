#!/bin/bash
# 

ini_file=uwsgi.ini
project=giant_autoops
base_dir=/home/frank/project/$project
pid_file=$base_dir/uwsgi.pid
stat_file=$base_dir/uwsgi.status
alias uwsgi='/home/frank/project/giant_autoops/bin/uwsgi'

show_fg_red(){ echo -e "\033[;31m$1 \033[0m";}
show_bg_red(){ echo -e "\033[;;41m$1 \033[0m";}
show_fg_white(){ echo -e "\033[;37m$1 \033[0m";}
show_bg_cyan(){ echo -e "\033[;;46m$1 \033[0m";}
show_bg_yellow(){ echo -e "\033[1;;43m$1 \033[0m";}

function start(){
    if [ -e $pid_file ];then
        show_bg_yellow "uwsgi实例正在运行"
    else
        show_fg_white "正在启动uwsgi实例..."
        cd ${base_dir}/$project/
        uwsgi --ini ${ini_file} >& /dev/null
        sleep 2
        if [ -e $pid_file ];then
            show_bg_cyan "uwsgi实例启动成功[`cat ${pid_file}`]"
        else
            show_bg_red "uwsgi实例启动失败"
        fi
    fi
}

function stop(){
    if [ -e $pid_file ];then
        show_fg_white "正在停止uwsgi实例...[`cat ${pid_file}`]"
        uwsgi --stop ${pid_file}
        sleep 2
        if [ -e $pid_file ];then
            show_bg_red "uwsgi实例停止失败"
        else
            show_bg_cyan "uwsgi实例停止成功"
        fi
    else
        show_bg_yellow "uwsgi实例已停止"
    fi
}

function status(){
    if [ -e $pid_file ];then
        show_fg_white "uwsgi实例运行状态[`cat ${pid_file}`]"
    else
        show_fg_white "uwsgi实例停止状态"
    fi
}

function reload(){
    uwsgi --reload ${pid_file}
}

function help(){
    show_fg_white "Usage: uwsgi [start|stop|restart|status|reload]"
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
