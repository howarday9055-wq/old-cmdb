import {Spinner} from './spin.js';

// 执行
$("#PlaybookExecute").on("click", function () {
    var url = $(this).attr("data-url");
    var if_check = $(this).closest("tr").find("input[name='check']").prop("checked");
    var if_list_tags = $(this).closest("tr").find("input[name='list-tags']").prop("checked");
    var if_list_hosts = $(this).closest("tr").find("input[name='list-hosts']").prop("checked");
    var data = {
        if_check: if_check,
        if_list_tags: if_list_tags,
        if_list_hosts: if_list_hosts
    };
    console.log(data);
    var opts = {
        lines: 13,
        length: 38,
        width: 17,
        radius: 45,
        scale: 1,
        corners: 1,
        color: '#000000',
        fadeColor: 'transparent',
        speed: 1,
        rotate: 0,
        animation: 'spinner-line-fade-quick',
        direction: 1,
        zIndex: 2e9,
        className: 'spinner',
        top: '50%',
        left: '50%',
        shadow: '0 0 1px transparent',
        position: 'absolute'
    };
    var spinner = new Spinner(opts);
    $.ajax({
        url: url,
        type: "POST",
        data: data,
        beforeSend: function(){
            $("#myspin").text("");
            var target = $("#myspin")[0];
            spinner.spin(target);
        },
        success: function(result){
            setTimeout(function () {
                spinner.spin();
            }, 300);
            $("#inventory-txt").text(result['inventory']);
            var pre_el = $("<pre></pre>").text(result['return_text']);
            $("#return-text").append(pre_el);
            $("#status_txt").val(result['status_txt']);
            // 背景颜色
            $("#status_txt").css({"background-color": "rgb(112,112,112)"});
            // 字体红色
            if(result['status_txt'] == "FAILED"){
                $("#status_txt").css({"color": "red", "font-weight": "bold"});
            }
            // 字体
            else if(result['status_txt'] == "UNREACHABLE"){
                $("#status_txt").css({"color": "#FF00FF", "font-weight": "bold"});
            }
            // 字体黄色
            else if(result['status_txt'] == "CHANGED"){
                $("#status_txt").css({"color": "yellow", "font-weight": "bold"});
            }
            // 字体绿色
            else if(result['status_txt'] == "OK"){
                $("#status_txt").css({"color": "green", "font-weight": "bold"})
            }
            $("#playbook-txt").val(result['playbook']);
            $("#start-time").val(result['start_time']);
            $("#stop-time").val(result['stop_time']);
            $("#extra-vars").text(result['extra_vars']);
            $("#playbook-result").css({"display": "block"});
            $("#playbooks-list").css({"display": "none"});
            $("title").text("Playbook结果");
        },
        error: function(xhr){
            alert(xhr.statusText);
        }
    })
});