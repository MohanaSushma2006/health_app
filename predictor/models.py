from django.db import models
from django.db import models
from django.contrib.auth.models import User

class Prediction(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    glucose = models.FloatField()
    bmi = models.FloatField()
    result = models.CharField(max_length=50)
    probability = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)

# Create your models here.
