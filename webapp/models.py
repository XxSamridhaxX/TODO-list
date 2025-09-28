from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
# Create your models here.


class Task(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE,null = True, blank = True)
    session_key = models.CharField(max_length = 40, null = True, blank = True)
    title = models.CharField(max_length=255)
    created_date = models.DateTimeField(auto_now_add=True)
    completed = models.BooleanField(default = False)
    completed_date = models.DateTimeField(null = True , blank = True)

    def save(self, *args, **kwargs):
        if self.completed and self.completed_date is None:
            self.completed_date = timezone.now()

        if not (self.completed) and self.completed_date:
            self.completed_date = None
        super().save(*args,**kwargs)

    def __str__(self):
        return self.title

