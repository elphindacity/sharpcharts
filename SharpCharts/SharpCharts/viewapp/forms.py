from django import forms
from django.http import request

from .models import Target, Knife, Game
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class CreateUserForm(UserCreationForm):
	class Meta:
		model = User
		fields = ['username', 'first_name', 'last_name',
				  'email', 'password1', 'password2']

class KnifeModelForm(forms.ModelForm):
	class Meta:
		model = Knife
		fields = ['name', 'brand', 'length', 'weight']

class TargetForm(forms.ModelForm):
	SHAPE_CHOICES = [
		('circle', 'Circle'),
		('square', 'Square'),
	]
	shape = forms.ChoiceField(choices=SHAPE_CHOICES)

	class Meta:
		model = Target
		fields = ['name', 'shape', 'rings', 'diameters']
		widgets = {
			'diameters': forms.TextInput(attrs={'placeholder':'[6, 18, 30]'}),
		}

		labels = {
			'rings': 'Number of Rings',
			'name': 'Target Name',
			'diameters': 'Diameters ( ex: [6,18,30] )',
		}

	def clean(self):
		cleaned_data = super().clean()
		num_areas = cleaned_data.get('num_areas')
		diameters = cleaned_data.get('diameters')

		# Validation logic
		if num_areas is not None and diameters is not None:
			if len(diameters) != num_areas:
				raise forms.ValidationError(
					f"The number of diameters ({len(diameters)}) must match the number of areas ({num_areas}).")
		return cleaned_data

class GameForm(forms.ModelForm):
	class Meta:
		model = Game
		fields = ['name', 'target', 'points_per_ring', 'sets', 'throws_per_set', 'spins_per_set']
		widgets = {
			'name': forms.TextInput(attrs={'placeholder': 'e.g., Backyard Practice'}),
			'points_per_ring': forms.TextInput(attrs={'placeholder':'[6, 18, 30]'}),
			'sets': forms.NumberInput(attrs={'min': 1}),
			'throws_per_set': forms.TextInput(attrs={'placeholder':'[3, 3, 3]'}),
			'spins_per_set': forms.TextInput(attrs={'placeholder':'[1, 1, 2]'}),
		}

class PlayForm(forms.Form):
	# Set up the look and feel here
	game = forms.ModelChoiceField(
		queryset = Game.objects.none(), # Start empty
		empty_label = "Select a Game",
		widget = forms.Select(attrs={'class': 'form-control'})
	)
	knife = forms.ModelChoiceField(
		queryset = Knife.objects.none(),
		empty_label = "Select a Knife",
		widget = forms.Select(attrs={'class': 'form-control'})
	)

	def __init__(self, *args, **kwargs):
		# Grab the user passed from the view
		user = kwargs.pop('user', None)
		super(PlayForm, self).__init__(*args, **kwargs)

		# Apply the filter if a user was provided
		if user:
			self.fields['game'].queryset = Game.objects.filter(user=user)
			self.fields['knife'].queryset = Knife.objects.filter(user=user)


from django import forms


class ScoreForm(forms.Form):
	def __init__(self, *args, **kwargs):
		# Expecting a list like [3, 3, 5]
		throws_per_set = kwargs.pop('throws_per_set', [])
		super().__init__(*args, **kwargs)

		# Enumerate through the list of integers
		for set_num, num_throws in enumerate(throws_per_set, start=1):
			for throw_num in range(1, num_throws + 1):
				field_name = f'set_{set_num}_throw_{throw_num}'
				self.fields[field_name] = forms.IntegerField(
					label=f'Throw {throw_num}',
					min_value=0,
                    required=True)

# class SearchForm(forms.Form):
# 	# ( value, label )
# 	FIELD_CHOICES = [
# 		('title', 'Title'),
# 		('author', 'Author'),
# 	]
#
# 	search_field = forms.ChoiceField(
# 		choices = FIELD_CHOICES,
# 		label = 'Search field',
# 		widget = forms.RadioSelect,
# 	)
#
