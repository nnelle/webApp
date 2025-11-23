from django.contrib import admin
from django.urls import path
from userauth import views
from django.conf.urls.static import static

urlpatterns = [
    path("", views.home),
    path('loginn', views.signup, name='signup'), 
    path("logout/", views.logout_view, name="logout"), 
    path("upload/", views.upload, name="upload"),
    path("like-post/<str:id>", views.likes, name="like-post"), 
    path("#<str:id>", views.home_post), 
    path("profile/<str:id_user>", views.profile), 
    path("follow/", views.follow, name="follow"), 
    path("delete/<str:id>", views.delete), 
    path("explore/", views.explore), 
    path("search-results/", views.search_results, name="search_results"), 
    path('lobby/', views.lobby),
    path('room/', views.room),
    path('get_token/', views.getToken),
    path('create_member/', views.createMember),
    path('get_member/', views.getMember),
    path('delete_member/', views.deleteMember),
    path('News/', views.News),
   

]

