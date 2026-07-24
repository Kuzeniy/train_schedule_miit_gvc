from django.contrib.auth.views import LoginView, LogoutView
from .forms import LoginForm


class CustomLoginView(LoginView):
    form_class = LoginForm
    template_name = 'registration/login.html'


class CustomLogoutView(LogoutView):
    pass