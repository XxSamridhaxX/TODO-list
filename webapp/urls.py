from django.urls import path,include
from . import views

from .api_views import TaskListApiView,LoginAPIView,LogoutAPIView, DeleteAPIView, EditAPIView

urlpatterns = [
    path('',views.homepage,name = 'home'),
    path('register/',views.register_view,name = 'register'),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("task/new/", views.task_create, name="task_create"),
    path("task/<int:task_id>/update", views.update_task, name="task_update"),
    path("task/<int:task_id>/delete", views.delete_task, name="task_delete"),


    # Defining Endpoints
    path("api/register/",views.register_api, name = "api-register"),
    # path("api/tasks/",views.task_list_api, name = "task-list-api"),
    # path("api/login/",views.login_api, name = "login-api"),
    # path("api/logout/",views.logout_api, name = "logout-api"),
    # Path for delete functionality
    # path("api/tasks/delete/<int:pk>/",views.delete_task_api, name = "delete-api"),
    # A path for editing the task
    # path("api/tasks/edit/<int:pk>/",views.edit_task_api, name = "edit-api"),



    # Experimenting using ClassBasedApiView
    path("api/tasks/",TaskListApiView.as_view(), name = "task-list-api"),
    path("api/login/",LoginAPIView.as_view(), name = "login-api"),
    path("api/logout/",LogoutAPIView.as_view(), name = "logout-api"),
    path("api/tasks/delete/<int:pk>/",DeleteAPIView.as_view(), name = "delete-api"),
    path("api/tasks/edit/<int:pk>/",EditAPIView.as_view(), name = "edit-api"),
    
]