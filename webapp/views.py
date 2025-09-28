from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from .forms import RegisterForm, TaskForm

from django.contrib.auth import login, authenticate, logout, logout
from django.contrib.auth.forms import AuthenticationForm

from django.contrib.auth.decorators import login_required
from django.db.models.functions import TruncDate

# Import datefield
from django.utils import timezone
today = timezone.now().today()


from .models import Task
# Create your views here.
def homepage(request):
    if request.user.is_authenticated:
        tasks = Task.objects.filter(user = request.user).order_by("-created_date")
        # tasks = Task.objects.filter(user = request.user)
        # tasks = tasks.annotate(created_date = TruncDate).order_by('created_day','created_date')
    else:
        if not request.session.session_key:
            request.session.create()
        tasks = Task.objects.filter(session_key = request.session.session_key).order_by("-created_date")
    context = {'tasks':tasks}
    return render(request, "webapp/homepage.html", context)

def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request,user)
            return redirect('home')
    else:
        form = RegisterForm()
    context = {'form':form}

    return render(request, 'webapp/register.html', context)

# from django.contrib import messages
def login_view(request):
    if request.method == "POST":
    #  Authentication form is a django inbuilt login validation form
    #  1.What it does is that it checks whether a username exists or not
    #  2. Checks whether the corresponding pw for this user name is matched or not.
    #  3. is_active is true or not
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            # form.get_user() is a function that returns authenticated user
            user = form.get_user()

            # Get all session Key
            session_key = request.session.session_key
            tasks = None
            # Session key ma bhako task assign garne logged in user lai
            if session_key:
                tasks = Task.objects.filter(user= None, session_key = session_key)
            
            login(request, user)
            
            if tasks:
                for task in tasks:
                    task.session_key = None
                    task.user = request.user
                    task.save()
            # messages.success(request,f"hi {request.user}")
            return redirect("home")
    else:
        form = AuthenticationForm()
    return render(request, "webapp/login.html", {"form": form})


def task_create(request):
    if request.method == "POST":
        form = TaskForm(request.POST)
        if form.is_valid():  # <-- missing check in your code
            task = form.save(commit=False)

            if request.user.is_authenticated:
                task.user = request.user
            else:
                if not request.session.session_key:
                    request.session.create()  # ensure a session exists
                task.session_key = request.session.session_key

            task.save()
            return redirect("home")
    else:
        form = TaskForm()

    context = {"form": form}
    return render(request, "webapp/task_create.html", context)


def update_task(request, task_id):
    if request.user.is_authenticated:
        task = get_object_or_404(Task, pk = task_id , user= request.user)
    else:
        task = get_object_or_404(Task, pk = task_id , session_key= request.session.session_key)
    if request.method == "POST":
        form = TaskForm(request.POST, instance = task)
        if form.is_valid():
            form.save()
            return redirect('home')
    
    else:
        form = TaskForm(instance=task)

    return render(request, "webapp/task_update.html", {"form": form})

def delete_task(request, task_id):
    if request.user.is_authenticated:
        task = get_object_or_404(Task, pk = task_id , user= request.user)
    else:
        task = get_object_or_404(Task, pk = task_id , session_key= request.session.session_key)
    if request.method == "POST":
        task.delete()
        return redirect('home')
    return render(request,"webapp/homepage.html",{"task":task})
    

@login_required
def logout_view(request):
    logout(request)
    return redirect("home")





# DRFS
from rest_framework.decorators import api_view,permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from .serializers import RegisterSerializer, TaskSerializer


@api_view(["POST"])
@permission_classes([AllowAny])
def register_api(request):
    serializer = RegisterSerializer(data = request.data)
    if serializer.is_valid():
        user = serializer.save() #When save method is used then create in serializer is invoke
        token,created = Token.objects.get_or_create(user=user)
        return Response({"token":token.key, "username":user.username},status = 200)
    return Response(serializer.errors, status = 400)



from django.views.decorators.csrf import csrf_exempt
# for token authentication
from rest_framework.authtoken.models import Token

@api_view(['POST'])
@permission_classes([AllowAny])
def login_api(request):
    u_name = request.data.get("username")
    passw = request.data.get("password")
 
    if(not u_name or not passw):
        return Response({"message": "No Username or Password"}, status=400)
    user = authenticate(request, username = u_name, password = passw)
        
    if user:
        # For new token creation in each login attempt
        token,created = Token.objects.get_or_create(user=user)
        return Response({"token":token.key, "username":user.username},status = 200)
    return Response({"error": "Invalid credentials"}, status=400)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout_api(request):
    logout(request)
    return Response({"message": "Logged out"}, status=200)


@api_view(["GET", "POST"])
def task_list_api(request):
    if request.method == "GET":

        if request.user.is_authenticated:
            tasks = Task.objects.filter(user=request.user,created_date__date= today).order_by('-created_date')
        else:
            # Logic for unauthenticated user not written
            tasks= {}
        serializer = TaskSerializer(tasks, many=True)


        return Response(serializer.data)

    elif request.method == "POST":
        serializer = TaskSerializer(data=request.data)
        if serializer.is_valid():
            task = serializer.save(
                user=request.user if request.user.is_authenticated else None,
                
                # Logic for unauthenticated user not written
                # session_key=request.session.session_key if not request.user.is_authenticated else None
            )
            return Response(TaskSerializer(task).data, status=201)
    return Response(serializer.errors, status=400)

@api_view(["Delete"])
@permission_classes([IsAuthenticated])
def delete_task_api(request,pk):
    try:
        task = Task.objects.get(pk=pk,user= request.user)
    except:
        return Response({"error":"Task Doesn't exist"},status = 404)
    
    task.delete()
    
    return Response({"message":"Task Deleted Successfully"},status=204)

# Endpoint for editing the task
@api_view(["PATCH","GET"])
@permission_classes([IsAuthenticated])
def edit_task_api(request,pk):
    try:
        task = Task.objects.get(pk=pk,user = request.user)
    except Task.DoesNotExist:
        return Response({'error':"Task not found"},status = 404)

    # For Getting the task with desired id
    if request.method == "GET":
        serializer = TaskSerializer(task)
        return Response(serializer.data)

    # For saving the task with desierd id
    if request.method == "PATCH":
        serializer = TaskSerializer(task, data = request.data , partial = True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
    return Response(serializer.errors, status = 400)
