import requests

url = 'http://smcdserver.ztgame.com:29997/emaysendMsg'
sms_default_config = {
    'priority': 5,
    'gametype': 2,
    'acttype': 66
}


def send_sms(tel, content, **kwargs):
    para = dict()
    para.update(dest_mobile=tel)
    para.update(msg_content=content.encode('gbk'))
    para.update(priority=kwargs.get('priority'))
    para.update(gametype=kwargs.get('gametype'))
    para.update(acttype=kwargs.get('acttype'))
    try:
        r = requests.get(url, params=para)
        msg = "发送成功"
        rc = 0
    except Exception as e:
        if "BadStatusLine('0|',)" in str(e):
            msg = "发送成功"
            rc = 0
        else:
            msg = "发送失败，原因：%s" % str(e)
            rc = 1
    return {"RC": rc, "MSG": msg}


if __name__ == "__main__":
    res = send_sms('17621938005', '测试：hello world', **sms_default_config)
    print(res)
