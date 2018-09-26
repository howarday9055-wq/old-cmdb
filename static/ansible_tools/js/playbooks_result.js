$(document).ready(function() {
    // 给返回状态加颜色
    var status_txt = $("#status_txt").val();
    $("#status_txt").css({"background-color": "rgb(112,112,112)"});
    if(status_txt == "FAILED"){
        $("#status_txt").css({"color": "red", "font-weight": "bold"});
    }
    else if(status_txt == "UNREACHABLE"){
        $("#status_txt").css({"color": "#FF00FF", "font-weight": "bold"});
    }
    else if(status_txt == "CHANGED"){
        $("#status_txt").css({"color": "yellow", "font-weight": "bold"});
    }
    else if(status_txt == "OK"){
        $("#status_txt").css({"color": "green", "font-weight": "bold"})
    }
});