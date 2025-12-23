from django.shortcuts import render

# Create your views here.
from .serializers import *
from django.http import JsonResponse
from rest_framework.permissions import IsAuthenticated
from rest_framework_jwt.authentication import JSONWebTokenAuthentication
from rest_framework.viewsets import ModelViewSet, ReadOnlyModelViewSet, GenericViewSet
from rest_framework.views import APIView
from rest_framework_jwt.utils import jwt_decode_handler
from rest_framework_jwt.settings import api_settings
from django_cas_ng import views as cas_views

class ProfileList(ModelViewSet):

    authentication_classes = [JSONWebTokenAuthentication]
    permission_classes = [IsAuthenticated, ]

    queryset = Profile.objects.filter(is_active=True).all().order_by('-id')
    serializer_class = UserSerializer


class RoleList(ModelViewSet):

    queryset = Role.objects.all()
    serializer_class = RoleSerializer

class PermList(ReadOnlyModelViewSet):
    """
    retrieve:返回权限信息
    """
    queryset = Permission.objects.all().order_by('-id')
    serializer_class = PermissionSerializer
    pagination_class = None

class GroupList(ModelViewSet):

    queryset = Group.objects.all().order_by('-id')
    serializer_class = GroupSerializer
    pagination_class = None


class UserInfo(APIView):
    """
    通过Token获取用户信息
    """
    authentication_classes = []
    permission_classes = []

    def get_rolename(self, roleid):
        try:
            role_list = []
            for item in Role.objects.filter(id__in=roleid):
                role_list.append(item.rmark)
            return role_list
        except AttributeError:
            return None

    def get(self, request):
        try:
            token = request.GET.get('token')
            toke_user = jwt_decode_handler(token)
            user_id = toke_user["user_id"]
            user_info = Profile.objects.get(pk=user_id)
            if user_info is not None:
                serializer = UserSerializer(user_info)
                res = serializer.data
                ip = request.META.get("HTTP_X_FORWARDED_FOR", "")
                if not ip:
                    ip = request.META.get("REMOTE_ADDR", "")
                res['ip'] = ip
                res['rolelist'] = self.get_rolename(res['roles'])
                data = {
                    "code": 20000,
                    "data": res,
                    "message": "SUCCESS"
                }
            else:
                data = {
                    "code": 50018,
                    "message": "Failed login with account"
                }

        except Exception as e:
            print(str(e))
            data = {
                    "code": 50024,
                    "message": "Token is NULL"
            }
        return JsonResponse(data)

class UserLogout(APIView):

    authentication_classes = []
    permission_classes = []
    def post(self, request):
        token = request.user
        print(token)
        res = {
            "code": 20000,
            "message": "Token Del"
        }

        return JsonResponse(res)

class CASLoginView(cas_views.CallbackView):
    """
    自定义CAS登录视图，生成JWT Token并返回给用户
    """
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        #CAS Login User
        if request.user.is_authenticated:
            jwt_payload_handler = api_settings.JWT_PAYLOAD_HANDLER
            jwt_encode_handler = api_settings.JWT_ENCODE_HANDLER
            print('Auth: {}'.format(request.user))
            payload = jwt_payload_handler(request.user)
            token = jwt_encode_handler(payload)

            return JsonResponse({"code": 20000, 'token': token})
        else:
            return JsonResponse({'error': 'Not CAS Login'})