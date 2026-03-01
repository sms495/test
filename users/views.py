from django.contrib import messages
from django.contrib.auth import authenticate, login, get_user_model
from django.shortcuts import render, redirect

User = get_user_model()


def login_view(request):
    if request.user.is_authenticated:
        return redirect('network:base')

    if request.method == 'POST':
        u_name = request.POST.get('username')
        p_word = request.POST.get('password')

        user = authenticate(request, username=u_name, password=p_word)

        if user is not None:
            login(request, user)
            return redirect('network:base')
        else:
            try:
                candidate = User.objects.get(username=u_name)
                if candidate.check_password(p_word):
                    if not candidate.is_active:
                        messages.error(request, "Ваш профиль неактивен. Обратитесь к администратору")
                    else:
                        messages.error(request, "Ошибка входа.")
                else:
                    messages.error(request, "Неверный логин или пароль.")
            except User.DoesNotExist:
                messages.error(request, "Неверный логин или пароль.")

    return render(request, 'users/login.html')


def base_view(request):
    if not request.user.is_authenticated:
        return redirect('users:login')

    return render(request, 'network/base.html')
