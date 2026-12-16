from django.urls import path

from . import views

urlpatterns = [
    path("", views.idea_list, name="idea_list"),
    path("ideas/new/", views.idea_create, name="idea_create"),
    path("ideas/<int:pk>/", views.idea_detail, name="idea_detail"),
    path("ideas/<int:pk>/vote/", views.vote, name="vote"),
    path("accounts/signup/", views.signup, name="signup"),
]
