import os
import sys
import django

pwd = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
sys.path.append(pwd)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "giant_autoops.settings")

django.setup()


from dns_switch.models import RecordInfo, IPInfo, DomainInfo
from opstools.dnssdk.alidns import describe_sub_domain_records

# sub_domain_list = ["stat.sdk", "passport.sdk", "passport-api.sdk", "channel.sdk", "plugin.sdk"]
sub_domain_list = ['frank.cn.test', ]
for sub_domain in sub_domain_list:
    RecordInfo.objects.filter(sub_domain=sub_domain).delete()
    # 从万网获取该子域名所有A记录
    res = describe_sub_domain_records(sub_domain)

    for item in res['DomainRecords']['Record']:
        print(sub_domain)
        print(item)
        if item['Status'] == 'enable'.upper():
            record_status = 0
        else:
            record_status = 1
        RecordInfo.objects.create(
            ip_data=IPInfo.objects.get(ip=item['Value']),
            sub_domain=item['RR'],
            domain=item['DomainName'],
            domain_data=DomainInfo.objects.get(domain=item['RR'] + "." + item['DomainName']),
            record_id=item['RecordId'],
            record_status=record_status,
            platform=1
        )
