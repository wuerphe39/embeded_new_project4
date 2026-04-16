from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('login/', views.login_view, name='login'),
    path('callback/', views.callback_view, name='callback'),
    path('analyze/', views.analyze_view, name='analyze'),
    path('result/<uuid:share_id>/', views.result_view, name='result'),
    path('logout/', views.logout_view, name='logout'),
]
