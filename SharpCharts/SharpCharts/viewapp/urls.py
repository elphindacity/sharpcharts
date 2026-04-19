from django.urls import path
from . import views

urlpatterns = [

	path("registration/", views.registration_page, name = "registration"),
	path("login/", views.login_page, name = "login"),
	path("logout/", views.logout_user, name = "logout"),
	path('activate/<uidb64>/<token>/', views.activate, name='activate'),

	# path("targets/", views.targets, name="targets"),
	path("targets/", views.target_list_view, name="targets"),
	path("targets/new/", views.new_target, name="new_target"),
	path('targets/delete/<int:pk>/', views.delete_target, name='delete_target'),
	path('targets/edit/<int:pk>/', views.edit_target, name='edit_target'),

	# path("knives/", views.knives, name="knives"),
	path("knives/", views.knife_list_view, name="knives"),
	path("knives/new/", views.new_knife, name="new_knife"),
	path('knives/delete/<int:pk>/', views.delete_knife, name='delete_knife'),
	path('knives/edit/<int:pk>/', views.edit_knife, name='edit_knife'),

	# path("games/", views.games, name="games"),
	path("games/", views.game_list_view, name="games"),
	path("games/new/", views.new_game, name="new_game"),
	path('games/delete/<int:pk>/', views.delete_game, name='delete_game'),
	path('games/edit/<int:pk>/', views.edit_game, name='edit_game'),

	# path("test/", views.test, name="test"),
	path('play/<int:game_id>/<int:knife_id>/', views.play, name='play'),

	path('stats/', views.stats, name="stats"),

	path("", views.mainpage, name="mainpage"),
]