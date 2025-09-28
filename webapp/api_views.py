from rest_framework.views import APIView
from rest_framework.decorators import api_view,permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from .serializers import RegisterSerializer, TaskSerializer
from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from .forms import RegisterForm, TaskForm
from django.contrib.auth import login, authenticate, logout, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.db.models.functions import TruncDate
from .models import Task
from rest_framework.authtoken.models import Token

from django.utils import timezone
today = timezone.now().today()

""" CLASS BASED( BOTH NORMAL AND GENERIC ) API VIEWS ARE HERE FUNCTION BASED API VIEWS ARE IN VIEWS"""


# class TaskListApiView(APIView):
#     permission_classes = [IsAuthenticatedOrReadOnly]

#     def get(self,request):
#         if request.user.is_authenticated:
#             tasks = Task.objects.filter(user = request.user, created_date__date = today).order_by("-created_date")
#         else:
# #             # Logic for unauthenticated user not writte
#             tasks= {}
#         serializer = TaskSerializer(tasks,many =True)
#         return Response(serializer.data,status = 200)
    
#     def post(self,request):
#         serializer = TaskSerializer(data=request.data)
#         if serializer.is_valid():
#             task = serializer.save(user = request.user if request.user.is_authenticated else None)
#             return Response({"message":"Successfully created task"}, status = 201)
#         return Response({"message":"Task Couldn't be created"},status = 400)


from rest_framework import generics
class LoginAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self,request):
        u_name = request.data.get("username")
        passw = request.data.get('password')

        if not u_name or not passw:
            return Response({"error":"Please fill form data completely"},status = 400)

        user = authenticate(username = u_name, password = passw)

        if user:
            token,created = Token.objects.get_or_create(user = user)
            return Response({"token":token.key,"username":user.username})
        return Response({"error": "Invalid credentials"}, status=400)

class LogoutAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self,request):
        request.user.auth_token.delete()
        return Response({'message':"logged out successfully"},status = 200)
    

# TaskListApiView using generic view
class TaskListApiView(generics.ListCreateAPIView):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        """
        This method decides which tasks will be returned on GET.
        DRF automatically calls this for you.
        """
        if self.request.user.is_authenticated:
            return Task.objects.filter(user= self.request.user,created_date__date = today)
        return Task.objects.none()
    
    """
        This method is automatically called on POST after .is_valid().
        We override it to attach the user before saving.
    """
    def perform_create(self, serializer):
        if self.request.user.is_authenticated:
            serializer.save(user = self.request.user)
        else:
            serializer.save(user = None)
    


    
class DeleteAPIView(APIView):
    permission_classes = [IsAuthenticated]
     
    def delete(self,request,pk):
        try:
            task = get_object_or_404(Task,user = request.user, pk = pk)
        except Task.DoesNotExist:
            return Response(status=404)
        task.delete()
        return Response({"message":"Task Deleted Successfully"},status=204)
    
class EditAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self,request,pk):
        try:
            task = get_object_or_404(Task,user = request.user, pk = pk)
        except Task.DoesNotExist:
            return Response(status=404)
        serializer = TaskSerializer(task)
        return Response(serializer.data)
    
    def patch(self,request,pk):
        try:
            task = get_object_or_404(Task, user = request.user, pk=pk)
        except Task.DoesNotExist:
            return Response(status = 404)
        serializer = TaskSerializer(task, data = request.data, partial = True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status = 400)


# class EditAPIView(generics.RetrieveUpdateAPIView):
#     serializer_class = TaskSerializer
#     permission_classes = [IsAuthenticated]

#     # def get_queryset(self):
#     #     return     
            
        

