from django.shortcuts import render
from django.http import HttpResponse, JsonResponse
from django.shortcuts import redirect
from django.urls import reverse
from rest_framework import viewsets
from opstools.serializers import GameIdSerializer
from opstools.models import GameId
from rest_framework.authentication import SessionAuthentication, BasicAuthentication
from django.contrib.auth.decorators import login_required
import json

# Create your views here.


class CsrfExemptSessionAuthentication(SessionAuthentication):

    def enforce_csrf(self, request):
        return


class GameIdViewSet(viewsets.ModelViewSet):
    queryset = GameId.objects.all()
    serializer_class = GameIdSerializer
    authentication_classes = (CsrfExemptSessionAuthentication, BasicAuthentication)


@login_required
def get_game_data(request):
    game_id_set = GameId.objects.all()
    game_id_dict = dict(data=[])
    for game in game_id_set:
        game_id_dict['data'].append({"id": game.id, 
                                     "game_id": game.game_id, 
                                     "game_name": game.game_name, 
                                     "comments": game.comments,})
    return JsonResponse(game_id_dict, safe=False)


@login_required
def show_game_id(request):
    if request.method == "GET":
        return render(request, "opstools/show_game_id.html", locals())


@login_required
def add_game_id(request):
    if request.method == "GET":
        return render(request, "opstools/add_game_id.html", locals())
    
    if request.method == "POST":
        game_id = request.POST.get("game_id", None)
        game_name = request.POST.get("game_name", None)
        game_memo = request.POST.get("game_memo", None)
        game_set = GameId.objects.values_list("game_id")
        game_id_list = []
        for item in game_set:
            game_id_list.append(item[0])
        if int(game_id) in game_id_list:
            message = "要新增的游戏ID(%s)已经存在" % game_id
            return JsonResponse({"message": message, })
        else:
            GameId.objects.get_or_create(game_id=game_id, game_name=game_name, comments=game_memo)
            message = "游戏ID(%s)添加成功" % game_id
            return JsonResponse({"message": message, })


@login_required
def edit_game_id(request, gameid):
    if request.method == "GET":
        try:
            game_ins = GameId.objects.get(game_id=int(gameid))
        except Exception as e:
            message = e
        return render(request, "opstools/edit_game_id.html", locals())

    if request.method == "POST":
        game_id = request.POST.get("game_id", None)
        game_name = request.POST.get("game_name", None)
        game_memo = request.POST.get("game_memo", None)
        if game_memo == "没有备注":
            GameId.objects.filter(game_id=gameid).update(game_id=game_id, game_name=game_name)
        else:
            GameId.objects.filter(game_id=gameid).update(game_id=game_id, game_name=game_name, comments=game_memo)
        message = "游戏ID(%s)=>(%s)编辑成功" % (gameid, game_id)
        return JsonResponse({"message": message, })



@login_required
def del_game_id(request, gameid):
    if request.method == "GET":
        GameId.objects.filter(game_id=gameid).delete()
        message = "游戏ID(%s)删除成功" % gameid
        return JsonResponse({"message": message, })
