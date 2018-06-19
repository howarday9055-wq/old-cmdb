$(document).ready(function () {
    var select_project_obj = document.getElementById("DeployProject");
    var select_project_option = select_project_obj.options;
    $(select_project_obj).change(function() {
        var selected_index = select_project_obj.selectedIndex;
        var project_name = select_project_option[selected_index].value
        $.ajax({
            url: "/gpublish/" + project_name + "/show_idc/",
            type: "GET",
            dataType: 'json',
            success: function(result, status, xhr) {
                var select_idc_obj = document.getElementById("DeployRoom")
                if(result) {
                    select_idc_obj.innerHTML = "";
                    var dataLength = result['idc_list'].length;
                    for (var i = 0; i < dataLength; i++) {
                        var select_idc_option = document.createElement("option");
                        select_idc_option.innerText = result['idc_list'][i];
                        select_idc_option.value = result['idc_list'][i];
                        select_idc_obj.appendChild(select_idc_option)
                    }
                }
            },
            error: function(xhr, status, error) {
                alert("错误提示：" + xhr.status + " " + xhr.statusText);
            }
        });
    });
});