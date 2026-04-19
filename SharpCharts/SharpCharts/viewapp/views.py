""" IMPORTS """

from django.contrib.auth import logout
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .decorators import authenticated_user, allowed_user
from django.contrib import messages

""" SIGN IN / SIGN UP """

from django.contrib.auth import authenticate, login


@authenticated_user
def login_page(request):
	if request.method == 'POST':
		username = request.POST.get('username')
		password = request.POST.get('password')
		user = authenticate(request, username=username, password=password)
		if user is not None:
			login(request, user)
			messages.success(request, 'You are now logged in.')
			return redirect('mainpage')
		else:
			messages.error(request, 'Invalid username or password.')
	return render(request, 'login.html')


from .forms import CreateUserForm
from django.contrib.auth.models import Group
from django.contrib.sites.shortcuts import get_current_site
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import EmailMessage


@authenticated_user
def registration_page(request):
	if request.method == 'POST':
		form = CreateUserForm(request.POST)
		if form.is_valid():
			# Create inactive user in visitor group
			new_user = form.save()
			new_user.is_active = False
			new_user.save()
			user = form.cleaned_data.get('username')
			group = Group.objects.get(name='Visitors')
			new_user.groups.add(group)
			# Send activation email
			current_site = get_current_site(request)
			subject = 'Activate your SharpCharts account'
			message = render_to_string('acc_active_email.html', {
				'user': new_user,
				'domain': current_site.domain,
				'uid': urlsafe_base64_encode(force_bytes(new_user.pk)),
				'token': default_token_generator.make_token(new_user),
			})
			email = EmailMessage(subject, message, to=[new_user.email])
			email.send()
			messages.success(request, f"{user}'s account created successfully.")
			messages.success(request, "Check your email to activate your account.")
			return redirect('login')
		else:
			messages.error(request, 'Error creating account.')
			return render(request, 'registration.html', {'form': form})
	form = CreateUserForm()
	context = {'form': form}
	return render(request, 'registration.html', context)


@login_required
def logout_user(request):
	logout(request)
	return redirect('login')


from django.utils.http import urlsafe_base64_decode
from django.utils.encoding import force_str
from django.contrib.auth.models import User


def activate(request, uidb64, token):
	try:
		# Decode the uid into the user's primary key
		uid = force_str(urlsafe_base64_decode(uidb64))
		user = User.objects.get(pk=uid)
	except (TypeError, ValueError, OverflowError, User.DoesNotExist):
		user = None

	if user is not None and default_token_generator.check_token(user, token):
		user.is_active = True
		user.save()
		messages.success(request, "Thank you for your email confirmation. Now you can login your account.")
		return redirect('login')
	else:
		messages.error(request, "Activation link is invalid!")
		return redirect('registration')


""" LOGGED IN SITE """
from .models import Game

from .forms import PlayForm


@login_required
def mainpage(request):
	if request.method == 'POST':
		# Pass both the submitted data AND the user
		form = PlayForm(request.POST, user=request.user)
		if form.is_valid():
			selected_game = form.cleaned_data['game']
			selected_knife = form.cleaned_data['knife']
			return redirect('play', game_id=selected_game.id, knife_id=selected_knife.id)
	else:
		# Pass the user to filter the initial dropdown list
		form = PlayForm(user=request.user)

	return render(request, 'main.html', {'form': form})


""" TARGETS """
from .forms import TargetForm
from .models import Target


@login_required
def targets(request):
	target_list = Target.objects.filter(user=request.user, active=True)
	return render(request, 'targets.html', {'target_list': target_list})


@login_required
def new_target(request):
	if request.method == 'POST':
		form = TargetForm(request.POST)
		if form.is_valid():
			target = form.save(commit=False)
			target.user = request.user  # Automatically assign the logged-in user
			target.save()
			messages.success(request, 'Target added successfully.')
			context = {
				'items': Target.objects.filter(user=request.user, active=True),
				'edit_url': 'edit_target',
				'delete_url': 'delete_target',
				'add_url': 'new_target'
			}
			return render(request, 'targets.html', context)
		else:
			messages.error(request, 'Error adding target.')
			return render(request, 'new_target.html', {'form': form})
	form = TargetForm()
	return render(request, 'new_target.html', {'form': form})


from django.shortcuts import get_object_or_404


@login_required
def delete_target(request, pk):
	# This ensures a user can only delete a target they actually own
	target = get_object_or_404(Target, pk=pk, user=request.user)

	if request.method == 'POST':
		# target.delete()
		target.active = False
		target.save()
		return redirect('targets')  # Redirect back to your list page

	return redirect('targets')  # Fallback if someone tries a GET request


# @login_required
# def edit_target(request, pk):
# 	target = get_object_or_404(Target, pk=pk)
#
# 	if request.method == "POST":
# 		# Only runs when you click 'Enter'
# 		form = TargetForm(request.POST, instance=target)
# 		if form.is_valid():
# 			form.save()
# 			return redirect('targets')
# 	else:
# 		form = TargetForm(instance=target)
#
# 	# This line MUST be outside the if/else blocks
# 	return render(request, "edit_target.html", {"form": form})

@login_required
def edit_target(request, pk):
	target = get_object_or_404(Target, pk=pk)

	if request.method == "POST":
		form = TargetForm(request.POST, instance=target)
		if form.is_valid():
			form.save()
			return redirect('targets')
	else:
		# Check if diameters is a list and join it into a string
		if isinstance(target.diameters, list):
			cleaned_diameters = ", ".join(map(str, target.diameters))
		else:
			# Fallback for empty/None values or if it's already a string
			cleaned_diameters = target.diameters or ""

		form = TargetForm(instance=target, initial={'diameters': cleaned_diameters})

	return render(request, "edit_target.html", {"form": form})


""" KNIVES """

from .models import Knife


@login_required
def knives(request):
	knife_list = Knife.objects.filter(user=request.user, active=True)
	return render(request, 'knives.html', {'knife_list': knife_list})


from .forms import KnifeModelForm


@login_required
def new_knife(request):
	if request.method == 'POST':
		form = KnifeModelForm(request.POST)
		if form.is_valid():
			knife = form.save(commit=False)
			knife.user = request.user  # Automatically assign the logged-in user
			knife.save()
			messages.success(request, 'Knife added successfully.')
			context = {
				'items': Knife.objects.filter(user=request.user, active=True),
				'edit_url': 'edit_knife',
				'delete_url': 'delete_knife',
				'add_url': 'new_knife'}
			return render(request, 'knives.html', context)
		else:
			messages.error(request, 'Error adding knife.')
			return render(request, 'new_knife.html', {'form': form})
	form = KnifeModelForm()
	return render(request, 'new_knife.html', {'form': form})


@login_required
def delete_knife(request, pk):
	knife = get_object_or_404(Knife, pk=pk, user=request.user)
	if request.method == 'POST':
		#knife.delete()
		knife.active = False
		knife.save()
		return redirect('knives')
	return redirect('knives')


@login_required
def edit_knife(request, pk):
	knife = get_object_or_404(Knife, pk=pk)

	if request.method == "POST":
		# Only runs when you click 'Enter'
		form = KnifeModelForm(request.POST, instance=knife)
		if form.is_valid():
			form.save()
			return redirect('knives')
	else:
		form = KnifeModelForm(instance=knife)

	# This line MUST be outside the if/else blocks
	return render(request, "edit_knife.html", {"form": form})


""" GAMES """


@login_required
def games(request):
	game_list = Game.objects.filter(user=request.user, active=True)
	return render(request, 'games.html', {'game_list': game_list})


from .forms import GameForm


@login_required
def new_game(request):
	if request.method == 'POST':
		form = GameForm(request.POST, user=request.user)
		if form.is_valid():
			game = form.save(commit=False)
			game.user = request.user  # Automatically assign the logged-in user
			game.save()
			messages.success(request, 'Game added successfully.')
			context = {
				'items': Game.objects.filter(user=request.user, active=True),
				'edit_url': 'edit_game',
				'delete_url': 'delete_game',
				'add_url': 'new_game'
			}
			return render(request, 'games.html', context)
		else:
			messages.error(request, 'Error adding game.')
			return render(request, 'new_game.html', {'form': form})
	form = GameForm(user=request.user)
	return render(request, 'new_game.html', {'form': form})


@login_required
def delete_game(request, pk):
	game = get_object_or_404(Game, pk=pk, user=request.user)
	if request.method == 'POST':
		#game.delete()
		game.active = False
		game.save()
		return redirect('games')
	return redirect('games')


# @login_required
# def edit_game(request, pk):
# 	game = get_object_or_404(Game, pk=pk)
#
# 	if request.method == "POST":
# 		# Only runs when you click 'Enter'
# 		form = GameForm(request.POST, instance=game)
# 		if form.is_valid():
# 			form.save()
# 			return redirect('games')
# 	else:
# 		form = GameForm(instance=game)
#
# 	# This line MUST be outside the if/else blocks
# 	return render(request, "edit_game.html", {"form": form})

@login_required
def edit_game(request, pk):
	# Ensure the user can only edit their own games
	game = get_object_or_404(Game, pk=pk, user=request.user)
	if request.method == "POST":
		# Pass both 'instance' AND 'user'
		form = GameForm(request.POST, instance=game, user=request.user)
		if form.is_valid():
			form.save()
			messages.success(request, 'Game updated successfully.')
			return redirect('games')
		else:
			messages.error(request, 'Please correct the errors below.')
	else:
		# Pass 'instance' and 'user' for the initial load
		form = GameForm(instance=game, user=request.user)

	return render(request, "edit_game.html", {"form": form})


""" PLAYING """


def get_target_rings(diameters, points_list):
	size = 100
	max_d = max(diameters)
	scale = size / max_d

	rings = []
	for d, pts in zip(diameters, points_list):
		scaled_size = d * scale
		offset = (size - scaled_size) / 2
		rings.append({
			'offset': offset,
			'size': scaled_size,
			'points': pts
		})
	# Sort descending (largest first) so small squares are drawn ON TOP
	return sorted(rings, key=lambda x: x['size'], reverse=True)


def test(request):
	# 1. Define your data
	diameters = [6, 18, 30]
	points = [3, 2, 1]  # 50 for the 6-unit, 10 for the 30-unit

	# 2. Call the function
	calculated_rings = get_target_rings(diameters, points)

	# 3. Pass it to the template via the context dictionary
	context = {
		'rings': calculated_rings,
	}
	return render(request, 'test.html', context)


from .forms import ScoreForm
from .models import Scoresheet


@login_required
def play(request, game_id, knife_id):
	game_instance = get_object_or_404(Game, id=game_id)
	knife_instance = get_object_or_404(Knife, id=knife_id)

	# Assuming game_instance.throws_per_set is the list [3, 3, 5]
	# or similar required by your ScoreForm
	throws_per_set = game_instance.throws_per_set

	if request.method == 'POST':
		form = ScoreForm(request.POST, throws_per_set=throws_per_set)
		if form.is_valid():
			# 1. Extract values in the correct order
			points_list = []
			for set_num, num_throws in enumerate(throws_per_set, start=1):
				for throw_num in range(1, num_throws + 1):
					field_name = f'set_{set_num}_throw_{throw_num}'
					points_list.append(form.cleaned_data[field_name])

			# 2. Create the Scoresheet instance
			Scoresheet.objects.create(
				user=request.user,
				game=game_instance,
				knife=knife_instance,
				points=points_list
			)
			return redirect('mainpage')  # Replace with your actual redirect name
	else:
		form = ScoreForm(throws_per_set=throws_per_set)

	context = {
		'game': game_instance,
		'knife': knife_instance,
		'form': form
	}
	return render(request, 'play.html', context)


def stats(request):
	score_list = Scoresheet.objects.filter(user=request.user, active=True).order_by('-date_played')
	return render(request, 'stats.html', {'score_list': score_list})


def knife_list_view(request):
	return render(request, 'knives.html', {
		'items': Knife.objects.filter(user=request.user, active=True),
		'edit_url': 'edit_knife',
		'delete_url': 'delete_knife',
		'add_url': 'new_knife'
	})


def target_list_view(request):
	return render(request, 'targets.html', {
		'items': Target.objects.filter(user=request.user, active=True),
		'edit_url': 'edit_target',
		'delete_url': 'delete_target',
		'add_url': 'new_target'
	})


def game_list_view(request):
	return render(request, 'games.html', {
		'items': Game.objects.filter(user=request.user, active=True),
		'edit_url': 'edit_game',
		'delete_url': 'delete_game',
		'add_url': 'new_game'
	})
