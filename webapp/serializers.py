from rest_framework import serializers
from .models import Task
from django.contrib.auth.models import User

class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ["id", "title", "completed", "user", "session_key"]


class RegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id','username','email','password']
        extra_kwargs = {"password": {"write_only":True},
        "email":{'required':True},
        }

    def create(self,validated_data):
        user = User.objects.create_user(
            username = validated_data['username'],
            email = validated_data['email'],
            password = validated_data['password']
        )
        return user

class TaskSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField() # Uses user.__str()__
    class Meta:
        model = Task 
        fields = ["user",'id',"title","created_date", 'completed']
        