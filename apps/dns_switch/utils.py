
from opstools.dnssdk.alidns import describe_sub_domain_records
from . import models


def update_aliyun_sub_domain_records(sub_domain):
    # 删除该子域名数据记录
    models.RecordInfo.objects.filter(sub_domain=sub_domain).delete()

    # 写入该子域名数据记录
    res = describe_sub_domain_records(sub_domain)
    for item in res['DomainRecords']['Record']:
        # if item['Status'] == 'enable'.upper():
        #     record_status = 0
        # else:
        #     record_status = 1
        record_status_choice_reverse = dict((v, k) for k, v in models.RecordInfo.record_status_choice)
        models.RecordInfo.objects.create(
            ip_data=models.IPInfo.objects.get(ip=item['Value']),
            sub_domain=item['RR'],
            domain=item['DomainName'],
            domain_data=models.DomainInfo.objects.get(domain=item['RR'] + "." + item['DomainName']),
            record_id=item['RecordId'],
            record_status=record_status_choice_reverse[item['Status'].lower()]
        )