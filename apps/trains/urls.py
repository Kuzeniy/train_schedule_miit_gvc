from django.urls import path
from . import views

app_name = 'schedule'

urlpatterns = [
    # Публичное расписание
    path('', views.ScheduleListView.as_view(), name='list'),
    path('train/<int:pk>/', views.TrainDetailView.as_view(), name='train_detail'),
    
    # Админка: поезда
    path('trains/', views.TrainListView.as_view(), name='train_list'),
    path('train/new/', views.TrainCreateView.as_view(), name='train_create'),
    path('train/<int:pk>/edit/', views.TrainUpdateView.as_view(), name='train_edit'),
    path('train/<int:pk>/delete/', views.TrainDeleteView.as_view(), name='train_delete'),
    path('train/<int:pk>/stops/', views.train_stops_edit, name='train_stops'),
    
    # Админка: станции
    path('stations/', views.StationListView.as_view(), name='station_list'),
    path('station/new/', views.StationCreateView.as_view(), name='station_create'),
    path('station/<int:pk>/edit/', views.StationUpdateView.as_view(), name='station_edit'),
    path('station/<int:pk>/delete/', views.StationDeleteView.as_view(), name='station_delete'),
    
    # Админка: маршруты
    path('routes/', views.RouteStopListView.as_view(), name='routestop_list'),
    path('route/<int:pk>/delete/', views.RouteStopDeleteView.as_view(), name='routestop_delete'),
    
    # Импорт
    path('import/', views.ImportView.as_view(), name='import'),
]