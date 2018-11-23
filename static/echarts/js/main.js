var qiuqiuSum = echarts.init($("#qiuqiu-sum")[0]);
var xiaobingSum = echarts.init($("#xiaobing-sum")[0]);
var mzt2Sum = echarts.init($("#mzt2-sum")[0]);
var jielanSum = echarts.init($("#jielan-sum")[0]);
var yyzySum = echarts.init($("#yyzy-sum")[0]);

var onlinePlayer = echarts.init($("#online-player")[0]);
var PCRegCount = echarts.init($("#pc-register-count")[0]);

var riskControlPass = echarts.init($("#risk-control-pass")[0]);
var riskControlHold = echarts.init($("#risk-control-hold")[0]);

var option = {
    title: {
        textStyle: {
            fontSize: '10px'
        }
    },
    tooltip: {
        trigger: 'axis'
    },
    legend: {
        orient: 'vertical',
        textStyle: {
            fontSize: '5px'
        },
        data: []
    },
    grid: {
        left: '3%',
        right: '4%',
        bottom: '3%',
        containLabel: true
    },
    toolbox: {
        show: true,
        feature: {
            magicType: {type: ['line', 'bar']},
            saveAsImage: {}
        }
    },
    xAxis: {
        type: 'category',
        boundaryGap: true,
        data: []
    },
    yAxis: {
        type: 'value',
    },
    series: []
};

qiuqiuSum.setOption(option);
xiaobingSum.setOption(option);
mzt2Sum.setOption(option);
jielanSum.setOption(option);
yyzySum.setOption(option);
// 游戏在线人数
onlinePlayer.setOption(option);

function set_option_sum(echarts_ins, result, game_name) {
    echarts_ins.setOption({
        title: {
            text: game_name + "\n充值总金额"
        },
        legend: {
            data: ["苹果客户端", "安卓客户端"]
        },
        xAxis: {
            data: result['x-date']
        },
        yAxis: {
            axisLabel: {
                formatter: function(value){
                    var t = parseInt(value), i, r;
                    for (t = t.toString().replace(/^(\d*)$/, "$1."), t = (t + "00").replace(/(\d*\.\d\d)\d*/, "$1"), t = t.replace(".", ","), i = /(\d)(\d{3},)/; i.test(t); )
                        t = t.replace(i, "$1,$2");
                    return t = t.replace(/,(\d\d)$/, ".$1"), r = t.split("."), r[1] == "00" && (t = r[0]), t + ' 元'
                }
            }
        },
        series: [
            {
                name: "苹果客户端",
                type: 'line',
                data: result[game_name]['IOS']['sum']
            },
            {
                name: "安卓客户端",
                type: 'line',
                data: result[game_name]['android']['sum']
            }
        ]
    });
}

var payment_url = $("div.payment-sum").attr("data-url");
console.log(payment_url);
$.ajax({
    url: payment_url,
    method: 'GET',
    dataType: 'json',
    success: function (result) {
        // 球球大作战
        set_option_sum(qiuqiuSum, result, "球球大作战");

        // 小兵大冲锋
        set_option_sum(xiaobingSum, result, "小兵大冲锋");

        // 征途二手游
        set_option_sum(mzt2Sum, result, "征途二手游");

        // 街篮
        set_option_sum(jielanSum, result, "街篮");

        // 月圆之夜
        set_option_sum(yyzySum, result, "月圆之夜");
    },
    error: function (xhr) {
        alert(xhr.statusText);
    }
});

var online_url = $("div#online-player").attr("data-url");
console.log(online_url);
$.ajax({
    url: online_url,
    method: 'GET',
    dataType: 'json',
    success: function(result){
        onlinePlayer.setOption({
            title: {
                text: "在线人数"
            },
            legend: {
                orient: 'horizontal',
                data: ["街机三国", "小兵大冲锋", "", "征途二手游", "街头篮球"]
            },
            xAxis: {
                data: result['x-date']
            },
            yAxis: {
                axisLabel: {
                    formatter: function(value){
                        var t = parseInt(value), i, r;
                        for (t = t.toString().replace(/^(\d*)$/, "$1."), t = (t + "00").replace(/(\d*\.\d\d)\d*/, "$1"), t = t.replace(".", ","), i = /(\d)(\d{3},)/; i.test(t); )
                            t = t.replace(i, "$1,$2");
                        return t = t.replace(/,(\d\d)$/, ".$1"), r = t.split("."), r[1] == "00" && (t = r[0]), t
                    }
                }
            },
            series: [
                {
                    name: "街机三国",
                    type: 'line',
                    data: result["街机三国"]
                },
                {
                    name: "小兵大冲锋",
                    type: 'line',
                    data: result["小兵大冲锋"]
                },
                {
                    name: "征途二手游",
                    type: 'line',
                    data: result["征途二手游"]
                },
                {
                    name: "街头篮球",
                    type: 'line',
                    data: result["街头篮球"]
                }
            ]
        });
    },
    error: function (xhr) {
        alert(xhr.statusText);
    }
})

var risk_control_url = $("div#risk-control-pass").attr("data-url");
console.log(risk_control_url);
var riskControlOption = {
    title: {
        show: false
    },
    grid: {
        top: 200
    },
    tooltip: {
        trigger: 'item',
        formatter: '{b}: {c} ({d}%)'
    },
    legend: {
        show: false,
        orient: 'vertical',
        left: 'right',
        data: []
    },
    series: [
        {
            type: 'pie',
            radius: '55%',
            avoidLabelOverlap: true,
            label: {
                normal: {
                    show: true,
                    position: 'outside',
                    formatter: '{b}\n{d}%'
                },
                emphasis: {
                    show: true,
                    textStyle: {
                        fontSize: '12',
                        fontWeight: 'bold'
                    }
                }
            },
            labelLine: {
                normal: {
                    show: true
                }
            },
            data: []
        }
    ]
};
riskControlPass.setOption(riskControlOption);
riskControlHold.setOption(riskControlOption);
PCRegCount.setOption(riskControlOption);

var pc_register_url = $("#pc-register-count").attr("data-url");
console.log(pc_register_url);
$.ajax({
    url: pc_register_url,
    method: "GET",
    dataType: "json",
    success: function(result){
        // var keys_list = Object.keys(result);
        // var data_list = [];
        // for (var i=0; i<keys_list.length; i++){
        //     data_list.push({name: keys_list[i], value: result[keys_list[i]]});
        // }
        keys_list = ['总注册账号数', '剩余可注册账号数'];
        data_list = [{name: '总注册账号数', value: result['截止当前总注册账号数为']}, {name: '剩余可注册账号数', value: result['截止当前剩余可注册账号数为']}]
        PCRegCount.setOption({
            legend: {
                data: keys_list
            },
            series: [
                {
                    data: data_list
                }
            ]
        });
    }
});

$.ajax({
    url: risk_control_url,
    method: 'GET',
    dataType: 'json',
    success: function(result){
        var pass_list = [],
            no_pass_list = [];
        var games_list = Object.keys(result);
        for (var i=0; i<games_list.length; i++){
            pass_list.push({value: result[games_list[i]]['pass'], name: games_list[i]});
            no_pass_list.push({value: result[games_list[i]]['n_pass'], name: games_list[i]});
        }
        riskControlPass.setOption({
            legend: {
                data: games_list
            },
            title: {
                text: "订单\n放行量"
            },
            series: [
                {
                    name: '风控游戏\n订单放行量',
                    data: pass_list
                }
            ]
        });
        riskControlHold.setOption({
            legend: {
                data: games_list
            },
            title: {
                text: "订单\n拦截量"
            },
            series: [
                {
                    name: '风控游戏\n订单拦截量',
                    data: no_pass_list
                }
            ]
        });
    },
    error: function (xhr) {
        alert(xhr.statusText);
    }
});