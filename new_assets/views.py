from assets.models import Asset
from django.contrib.auth.models import User
from new_assets.serializers import AssetSerializer
from new_assets.serializers import UserSerializer
from rest_framework import generics
from rest_framework import permissions
from rest_framework import authentication
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.reverse import reverse
from new_assets.permissions import IsOwnerOrReadOnly
from new_assets.authentication import CsrfExemptSessionAuthentication
# Create your views here.


@api_view(['GET', ])
def asset_root(request, format=None):
    return Response({
        'users': reverse("new_assets:user-list", request=request, format=format),
        'assets': reverse("new_assets:asset-list", request=request, format=format)
    })


class AssetList(generics.ListCreateAPIView):
    queryset = Asset.objects.all()
    serializer_class = AssetSerializer
    permission_classes = (permissions.IsAuthenticatedOrReadOnly, )
    authentication_classes = (CsrfExemptSessionAuthentication, authentication.BasicAuthentication)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class AssetDetail(generics.RetrieveUpdateDestroyAPIView):
    lookup_field = "private_ip1"
    queryset = Asset.objects.all()
    serializer_class = AssetSerializer
    permission_classes = (permissions.IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly, )
    authentication_classes = (CsrfExemptSessionAuthentication, authentication.BasicAuthentication)


class UserList(generics.ListAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer


class UserDetail(generics.RetrieveAPIView):
    lookup_field = "pk"
    queryset = User.objects.all()
    serializer_class = UserSerializer
