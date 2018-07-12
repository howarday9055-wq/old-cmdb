from __future__ import absolute_import, unicode_literals
from celery import shared_task
from django.core.mail import send_mail

@shared_task
def sendemail(subject, message, from_email, recipient_list, **kwargs):
    try:
        html_message = kwargs.get("html_message")
        send_mail(subject, message, from_email, recipient_list, html_message=html_message)
        return {"status": 0, "msg": "发送成功"}
    except Exception as e:
        print(e)
        return {"status": 1, "msg": e}