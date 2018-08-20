;(function ($) {
    var url = $("#projects_name").attr("data-url");
    $("#projects_name").DataTable({
        "pagingType": "full_numbers",
        "processing": true,
        "columnDefs": [
            {
                targets: [2,3,4],
                className: "center aligned"
            }
        ],
        "language": {
              "search": "搜索: ",
              "lengthMenu": "显示 _MENU_ 条",
              "zeroRecords": "没有您要搜索的内容",
              "info": "从 _START_ 到 _END_ 条记录 总记录数为 _TOTAL_ 条",
              "infoEmpty": "记录数为0",
              "infoFiltered": "(全部记录数 _MAX_ 条)",
              "infoPostFix": "",
              "paginate": {
                  "sFirst": "第一页",
                  "sPrevious": "上一页",
                  "sNext": "下一页",
                  "sLast": "最后一页"
              }
        }
    });

    layui.use(['layer', 'form'], function(){
        var layer = layui.layer,
            form = layui.form;

    });

    // 删除
    $("#projects_name .ProjectDelete").on("click", function () {
        var project_id = $(this).closest("tr").find(".project_id").text();
        var url = $(this).attr("data-url");
        layer.confirm("确定删除此项？", {
            btn: ["确认", "取消"], title: "提示"
        }, function(index){
            $.ajax({
                url: url,
                type: "GET",
                success: function(result){
                    // layer.msg(result['msg'] + " " + " 请手动刷新页面", {icon: 1, time: 3000});
                    layer.confirm(result['msg'], {icon: 1, title: "提示"}, function(){
                        window.location.reload();
                    });
                }
            });
            // window.location.reload();
        }, function(index){
            layer.msg("已取消", {icon: 0, time: 2000});
        });
    });

    layui.use('layer', function(){
        var message = $("#return_msg").text();
        if (message.search("成功") != -1){
            layer.msg(message, {icon: 1});
        }
        else if (message.search("失败") != -1){
           layer.confirm(message, {icon: 2, title: "出错提示"});
        }
    });
})(jQuery);