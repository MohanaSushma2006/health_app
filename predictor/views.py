from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from .models import Prediction

import pickle
import numpy as np
import os


# ✅ Load ML Model
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
model_path = os.path.join(BASE_DIR, 'model.pkl')
model = pickle.load(open(model_path, 'rb'))


# 🔐 LOGIN PAGE
def login_page(request):
    return render(request, 'login.html')


# 🔐 LOGIN FUNCTION
def login_user(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('/home/')
        else:
            return render(request, 'login.html', {
                'error': 'Invalid Username or Password ❌'
            })

    return redirect('/')


# 🔐 LOGOUT
def logout_user(request):
    logout(request)
    return redirect('/')


# 🏠 HOME PAGE
def home(request):
    if request.user.is_authenticated:
        history = Prediction.objects.filter(user=request.user).order_by('-created_at')
        return render(request, 'index.html', {'history': history})
    return redirect('/')


# 🤖 PREDICT FUNCTION
def predict(request):
    if request.method == 'POST':
        try:
            preg = float(request.POST.get('preg'))
            glucose = float(request.POST.get('glucose'))
            bp = float(request.POST.get('bp'))
            skin = float(request.POST.get('skin'))
            insulin = float(request.POST.get('insulin'))
            bmi = float(request.POST.get('bmi'))
            dpf = float(request.POST.get('dpf'))
            age = float(request.POST.get('age'))

            data = np.array([[preg, glucose, bp, skin, insulin, bmi, dpf, age]])

            prediction = model.predict(data)
            probability = model.predict_proba(data)[0][1] * 100
            probability = round(probability, 2)

            if prediction[0] == 1:
                result = "Diabetic(High Risk)"
            else:
                result = "Not-Diabetic(Low Risk)"

            # Save history
            if request.user.is_authenticated:
                Prediction.objects.create(
                    user=request.user,
                    glucose=glucose,
                    bmi=bmi,
                    result=result,
                    probability=probability
                )

        except:
            result = "Invalid Input ❌"
            probability = None

        history = Prediction.objects.filter(user=request.user).order_by('-created_at')

        return render(request, 'index.html', {
            'result': result,
            'probability': probability,
            'history': history
        })

    return redirect('/home/')


# 📝 REGISTER
def register(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            return render(request, 'register.html', {
                'error': 'Passwords do not match ❌'
            })

        if User.objects.filter(username=username).exists():
            return render(request, 'register.html', {
                'error': 'Username already exists ❌'
            })

        # ✅ IMPORTANT
        user = User.objects.create_user(username=username, password=password)
        user.save()

        return redirect('/')

    return render(request, 'register.html')


# 🔑 FORGOT PASSWORD
def forgot_password(request):
    if request.method == "POST":
        username = request.POST.get('username')
        new_password = request.POST.get('password')

        try:
            user = User.objects.get(username=username)
            user.set_password(new_password)
            user.save()

            return redirect('/')   # login page ki

        except User.DoesNotExist:
            return render(request, 'forgot.html', {
                'error': 'User not found ❌'
            })

    return render(request, 'forgot.html')