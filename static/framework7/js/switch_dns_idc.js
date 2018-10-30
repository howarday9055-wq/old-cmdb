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
    'login-test', 'beacon-ztgame', 'pay', 'sdk-ball-pay', 'sdk-m-pay', 'sdkbg-m-pay', 'gamm-ztgame-com', 'login-ztgame-com',
    'reg-ztgame-com', 'my-ztgame-com', 'nocaptcha-ztgame-com', 'rd-login-ztgame', 'zcsdk-ztgame-com', 'bridge-qihu-ztgame-com'];
$.each(projects, function (index, element) {
    $$("input." + element).on('click change', function () {
        var idc = $$(this).parent().siblings("span").attr("data-idc");
        var project = $$("div." + element).text();
        var status = $$(this).prop("checked");
        var post_url = $$("div." + element).attr("data-url");
        var data = {
            idc: idc,
            project: project,
            status: status,
            url: post_url,
        }
        app.request.post(post_url, data, function (result) {
            app.dialog.alert(result.msg, "提示", function () {
                if (result.return_code == 1) {
                    if (!status) {
                        console.log("false");
                        $$("span[data-idc='" + idc + "']." + element).next().children("input." + element).prop("checked", true);
                    }
                    else {
                        console.log("true");
                        $$("span[data-idc='" + idc + "']." + element).next().children("input." + element).prop("checked", false);
                    }
                }
            });
        }, function (xhr) {
            app.dialog.alert(xhr.statusText);
        }, "json");
        console.log(data);
    });
});
