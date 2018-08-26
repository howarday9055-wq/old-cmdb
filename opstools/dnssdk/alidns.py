#!/usr/bin/env python
# -*- coding:utf-8 -*-

from aliyunsdkcore.client import AcsClient
from aliyunsdkalidns.request.v20150109 import DescribeDomainInfoRequest
from aliyunsdkalidns.request.v20150109 import DescribeDomainRecordsRequest
from aliyunsdkalidns.request.v20150109 import DescribeDomainRecordInfoRequest
from aliyunsdkalidns.request.v20150109 import UpdateDomainRecordRequest
from aliyunsdkalidns.request.v20150109 import SetDomainRecordStatusRequest
from aliyunsdkalidns.request.v20150109 import DescribeSubDomainRecordsRequest
import json
import sys
import os


# domain_name = "mobileztgame.com"

def _client():
    access_key_id = "wUD3pKstrvSNy7Vh"
    access_key_secret = "nbki6PD1BVj9XhXebQTJCKutGEJYS6"
    client = AcsClient(access_key_id, access_key_secret)
    return client


def _dump_file(data, fn):
    base_dir = "/data/giant/dnssdk"
    if not os.path.isdir(base_dir):
        os.makedirs(base_dir, mode=0o755)
    fp = os.path.join(base_dir, fn)
    f = open(fp, 'w')
    json.dump(data, f)
    f.close()


def describe_domain_info(domain_name):
    request = DescribeDomainInfoRequest.DescribeDomainInfoRequest()
    request.set_DomainName(domain_name)
    client = _client()
    result = client.do_action_with_exception(request)
    result_dict = json.loads(result)
    # 写入文件
    fn = sys._getframe().f_code.co_name + ".json"
    _dump_file(result_dict, fn)
    return result_dict


def describe_domain_records(domain_name, type="A"):
    request = DescribeDomainRecordsRequest.DescribeDomainRecordsRequest()
    request.set_DomainName(domain_name)
    request.set_PageSize(500)
    request.set_TypeKeyWord(type)
    request.set_accept_format("json")
    client = _client()
    result = client.do_action_with_exception(request)  # bytes 类型
    result_dict = json.loads(result)
    # 写入文件
    fn = sys._getframe().f_code.co_name + ".json"
    _dump_file(result_dict, fn)
    return result_dict


def describe_sub_domain_records(sub_domain, domain_name="mobileztgame.com", type="A"):
    request = DescribeSubDomainRecordsRequest.DescribeSubDomainRecordsRequest()
    request.set_SubDomain(sub_domain + "." + domain_name)
    request.set_Type(type)
    client = _client()
    result = client.do_action_with_exception(request)
    result_dict = json.loads(result)
    # 写入文件
    fn = sys._getframe().f_code.co_name + ".json"
    _dump_file(result_dict, fn)
    return result_dict


def describe_domain_record_info(record_id):
    request = DescribeDomainRecordInfoRequest.DescribeDomainRecordInfoRequest()
    request.set_RecordId(record_id)
    client = _client()
    result = client.do_action_with_exception(request)
    result_dict = json.loads(result)
    # 写入文件
    fn = sys._getframe().f_code.co_name + ".json"
    _dump_file(result_dict, fn)
    return result_dict


def update_domain_recored(record_id, rr, type, value, ttl=600, line="default"):
    request = UpdateDomainRecordRequest.UpdateDomainRecordRequest()
    request.set_RecordId(record_id)
    request.set_RR(rr)
    request.set_Type(type)
    request.set_Value(value)
    request.set_TTL(ttl)
    request.set_Line(line)
    client = _client()
    result = client.do_action_with_exception(request)
    result_dict = json.loads(result)
    # 写入文件
    fn = sys._getframe().f_code.co_name + ".json"
    _dump_file(result_dict, fn)
    return result_dict


def set_domain_record_status(record_id, status):
    request = SetDomainRecordStatusRequest.SetDomainRecordStatusRequest()
    request.set_RecordId(record_id)
    request.set_Status(status.capitalize())
    client = _client()
    result = client.do_action_with_exception(request)
    result_dict = json.loads(result)
    # 写入文件
    fn = sys._getframe().f_code.co_name + ".json"
    _dump_file(result_dict, fn)
    return result_dict
