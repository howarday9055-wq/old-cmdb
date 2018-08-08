from django.shortcuts import render
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework.renderers import JSONRenderer
from rest_framework.parsers import JSONParser
from assets.models import Asset
from new_assets.serializers import AssetSerializer

from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from assets.models import Asset
from new_assets.serializers import AssetSerializer

# Create your views here.


@csrf_exempt
@api_view(['GET', 'POST'])
def assets_list(request, format=None):
    """
    列出所有的code asset, 或创建一个新的asset。
    """
    if request.method == "GET":
        asset_set = Asset.objects.all()
        queryset_dict_serializer = AssetSerializer(instance=asset_set, many=True)
        return Response(queryset_dict_serializer.data)

    elif request.method == "POST":
        json_dict = JSONParser().parse(request)
        json_dict_serializer = AssetSerializer(data=json_dict)
        if json_dict_serializer.is_valid():
            json_dict_serializer.save()
            return Response(json_dict_serializer.data, status=status.HTTP_201_CREATED)
        return Response(json_dict_serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@csrf_exempt
@api_view(['GET', 'PUT', 'DELETE'])
def assets_detail(request, pk, format=None):
    """
    获取，更新或删除一个 code asset。
    """
    try:
        asset_ins = Asset.objects.get(pk=pk)
    except Asset.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == "GET":
        queryins_dict_serializer = AssetSerializer(instance=asset_ins)
        return Response(queryins_dict_serializer.data)

    elif request.method == "PUT":
        json_dict = JSONParser().parse(request)
        json_dict_serializer = AssetSerializer(instance=asset_ins, data=json_dict)
        if json_dict_serializer.is_valid():
            json_dict_serializer.save()
            return Response(json_dict_serializer.data)
        return Response(json_dict_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == "DELETE":
        asset_ins.delete()
        return HttpResponse(status=204)
