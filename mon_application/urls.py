from django.contrib import admin
from django.urls import path
from mon_application import views

urlpatterns = [
    path('', views.Home, name='Home'),
    path('etablissements/', views.etablissement_list, name='etablissement_list'),
    path('detail_etablissement/<int:id>/', views.detail_etablissement, name='detail_etablissement'),
    path('creer_etablissement/', views.creer_etablissement, name='creer_etablissement'),
    path('carte/', views.carte, name='carte'),
    path('api/etablissements/', views.api_etablissements, name='api_etablissements'),
    path('api/communes/', views.api_communes, name='api_communes'),
]