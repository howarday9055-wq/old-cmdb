chooseProject();

function chooseProject(){
    var select_obj = document.getElementById("DeployProject");
    var select_opt = select_obj.options;
    select_obj.onchange = function(){
        var index = select_obj.selectedIndex;
        if(index > 0){
            alert("请确认发布项目，再次选择请刷新" + "\n已选项目：" + select_opt[index].value);
        }
        $.ajax({
            url: "/gpublish/submit/project/",
            type: "POST",
            data: {"project": select_opt[index].value, "memo": "submit project"},
            dataType: "json",
            success: function (data, status) {
                //alert("数据：\n" + data + "\n状态：" + status);
                var PreVer = document.getElementById("PreVersion");
                if (data) {
                    PreVer.innerHTML = "";
                    var versionLen = data['preversion'].length;
                    for (var i = 0; i < versionLen; i++) {
                        var versionOpt = document.createElement('option')
                        versionOpt.innerText = data['preversion'][i];
                        versionOpt.value = data['preversion'][i];
                        PreVer.appendChild(versionOpt);
                    }
                }
            },
            error: function(xhr){
                alert("错误提示：" + xhr.status + " " + xhr.statusText);
            }
        });
    }
}