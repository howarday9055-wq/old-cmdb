var app = new Framework7({
    // App root element
    root: '#app',
    // App Name
    name: 'My App',
    // App id
    id: 'com.myapp.test',
    // Enable swipe panel
    panel: {
        swipe: 'left',
    },
    // Add default routes
    routes: [
        {
            path: '/about/',
            url: 'about.html',
        },
    ],
    // ... other parameters
    dialog: {
        title: "提示",
        buttonOk: "确认",
        buttonCancel: "取消"
    }
});

var mainView = app.views.create('.view-main');


var $$ = Dom7;

// switch_dns_idc_ali and switch_dns_idc_pod
var projects = ['pay-sdk', 'passport-api-sdk', 'passport-sdk', 'channel-sdk', 'plugin-sdk', 'stat-sdk', 'frank-cn-test',
    'login-test', 'beacon-ztgame'];
$.each(projects, function (index, element) {
    $$("input." + element).on('click change', function () {
        var idc_line = $$(this).parent().siblings("span").attr("data-idc-line");
        var value = $$(this).parent().siblings("span").attr("data-value");
        var project = $$("div." + element).text();
        var status = $$(this).prop("checked");
        var post_url = $$("div." + element).attr("data-url");
        var data = {
            idc_line: idc_line,
            project: project,
            status: status,
            value: value,
            url: post_url,
        }
        app.request.post(post_url, data, function (result) {
            app.dialog.alert(result.msg, "提示", function () {
                if (result.return_code == 1) {
                    if (!status) {
                        console.log("false");
                        $$("span[data-idc-line='" + idc_line + "'][data-value='" + value + "']").next().children("input." + element).prop("checked", true);
                    }
                    else {
                        console.log("true");
                        $$("span[data-idc-line='" + idc_line + "'][data-value='" + value + "']").next().children("input." + element).prop("checked", false);
                    }
                }
            });
        }, function (xhr) {
            app.dialog.alert(xhr.statusText);
        }, "json");
        console.log(data);
    });
});
