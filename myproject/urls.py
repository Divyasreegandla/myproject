"""
URL configuration for myproject project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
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
from django.urls import path,include
from django.conf import settings
from django.conf.urls.static import static
from app import views
from rest_framework import permissions
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework.routers import DefaultRouter
from app.views import CommentViewSet,ActivityViewSet,toggle_notifications

schema_view = get_schema_view(
    openapi.Info(
      title="Blog API Documentation",
      default_version='v1',
      description="API for Comments, Activities, and Notifications",
   ),
   public=True,
   permission_classes=(permissions.AllowAny,),
)

router = DefaultRouter()
router.register(r'comments', CommentViewSet)
router.register(r'activities', ActivityViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('',include('app.urls')),
    #Blog
    path('posts/',views.list_posts),  #get
    path('posts/create/',views.create_post),  #create
    path('posts/<int:id>/update/',views.update_post), #update
    path('posts/<int:id>/delete/',views.delete_post), #delete
    path('posts/<int:id>/view',views.get_by_id),  #view by id

    #Gallery
    path('gallery/',views.list_images), #get
    path('gallery/upload/',views.upload_image),  #upload
    path('gallery/<int:id>/update/',views.update_image), #update
    path('gallery/<int:id>/delete/',views.delete_image), #delete
    path('gallery/<int:id>/view/',views.gallery_view),

    path('api/', include(router.urls)),
    path('api/docs/', schema_view.with_ui('swagger',cache_timeout=0), name='schema-swagger-ui'),
    path('api/toggle-notifications/', toggle_notifications),
    path('comments/',views.comment_page),
]
if settings.DEBUG:
    urlpatterns+=static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)
