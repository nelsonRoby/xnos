"""ynos URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include, re_path
import django_cas_ng.views as casviews
#SWAG
from rest_framework import permissions

# from drf_yasg.views import get_schema_view
# from drf_yasg import openapi

# schema_view = get_schema_view(
#     openapi.Info(
#         title="Ynos API",
#         default_version='v1',
#         description="YuanFang Software",
#         terms_of_service="http://ynos.yfyun.gtland/api",
#         contact=openapi.Contact(email="ynos@yfyun.net"),
#         license=openapi.License(name="BSD License"),
#     ),
#     public=True,
#     permission_classes=(permissions.AllowAny, ),
# )

urlpatterns = [
    # re_path(r'^swagger(?P<format>\.json|\.yaml)$', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    # re_path(r'^swagger/$', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    # re_path(r'^redoc/$', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),

    #path('admin/', admin.site.urls),
    path('cmdb/', include(('cmdb.urls', 'cmdb'), namespace='cmdb')),
    path('user/', include(('user.urls', 'user'), namespace='user')),

    # cas login
    path('cas/login', casviews.LoginView.as_view(), name='cas_ng_login'),
    path('cas/logout', casviews.LogoutView.as_view(), name='cas_ng_logout'),
    path('cas/callback', casviews.CallbackView.as_view(), name='cas_ng_callback'),

]
