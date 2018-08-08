from rest_framework import status
from django.http import Http404
from rest_framework.views import APIView
from rest_framework.response import Response
from assets.models import Asset
from new_assets.serializers import AssetSerializer

# Create your views here.


class AssetList(APIView):
    """
    列出所有的code asset, 或创建一个新的asset。
    """
    def get(self, request, format=None):
        asset_set = Asset.objects.all()
        queryset_dict_serializer = AssetSerializer(instance=asset_set, many=True)
        return Response(queryset_dict_serializer.data)

    def post(self, request, format=None):
        json_dict_serializer = AssetSerializer(data=request.data)
        if json_dict_serializer.is_valid():
            json_dict_serializer.save()
            return Response(json_dict_serializer.data, status=status.HTTP_201_CREATED)
        return Response(json_dict_serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AssetDetail(APIView):
    """
    获取，更新或删除一个 code asset。
    """
    def get_object(self, pk):
        try:
            return Asset.objects.get(pk=pk)
        except Asset.DoesNotExist:
            return Http404

    def get(self, request, pk, format=None):
        asset_ins = self.get_object(pk)
        queryins_dict_serializer = AssetSerializer(instance=asset_ins)
        return Response(queryins_dict_serializer.data)

    def put(self, request, pk, format=None):
        asset_ins = self.get_object(pk)
        json_dict_serializer = AssetSerializer(instance=asset_ins, data=request.data)
        if json_dict_serializer.is_valid():
            json_dict_serializer.save()
            return Response(json_dict_serializer.data)
        return Response(json_dict_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk, format=None):
        asset_ins = self.get_object(pk)
        asset_ins.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

