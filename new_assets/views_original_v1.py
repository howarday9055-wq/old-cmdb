from django.shortcuts import render
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework.renderers import JSONRenderer
from rest_framework.parsers import JSONParser
from assets.models import Asset
from new_assets.serializers import AssetSerializer

# Create your views here.
# """
class JSONResponse(HttpResponse):
    '''
    An HttpResponse that renders its content into JSON
    '''
    def __init__(self, data, safe=True, **kwargs):
        if safe and not isinstance(data, dict):
            raise TypeError(
                'In order to allow non-dict objects to be serialized set the safe parameter to False.'
            )
        kwargs.setdefault('content_type', 'application/json')
        content = JSONRenderer().render(data)
        super(JSONResponse, self).__init__(content, **kwargs)
# """


@csrf_exempt
def assets_list(request):
    """
    列出所有的code asset, 或创建一个新的asset。
    """
    if request.method == "GET":
        asset_set = Asset.objects.all()
        queryset_dict_serializer = AssetSerializer(instance=asset_set, many=True)
        return JSONResponse(queryset_dict_serializer.data, safe=False)

    elif request.method == "POST":
        json_dict = JSONParser().parse(request)
        json_dict_serializer = AssetSerializer(data=json_dict)
        if json_dict_serializer.is_valid():
            json_dict_serializer.save()
            return JSONResponse(json_dict_serializer.data, status=201)
        return JSONResponse(json_dict_serializer.errors, status=400)


@csrf_exempt
def assets_detail(request, pk):
    """
    获取，更新或删除一个 code asset。
    """
    try:
        asset_ins = Asset.objects.get(pk=pk)
    except Asset.DoesNotExist:
        return HttpResponse(status=404)

    if request.method == "GET":
        queryins_dict_serializer = AssetSerializer(instance=asset_ins)
        return JSONResponse(queryins_dict_serializer.data)

    elif request.method == "PUT":
        json_dict = JSONParser().parse(request)
        json_dict_serializer = AssetSerializer(instance=asset_ins, data=json_dict)
        if json_dict_serializer.is_valid():
            json_dict_serializer.save()
            return JSONResponse(json_dict_serializer.data)
        return JSONResponse(json_dict_serializer.errors, status=400)

    elif request.method == "DELETE":
        asset_ins.delete()
        return HttpResponse(status=204)
