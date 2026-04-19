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
		('square', 'Square'),
		('circle', 'Circle'),
	]
	shape = forms.ChoiceField(choices=SHAPE_CHOICES)

	diameters = forms.CharField(
		label='Diameters',
		widget=forms.TextInput(attrs={'placeholder': '6, 18, 30'}),
		help_text="Enter inches, separated by commas ( ex: 6, 18, 30 )"
	)

	class Meta:
		model = Target
		fields = ['name', 'shape', 'rings', 'diameters']
		labels = {
			'rings': 'Number of Rings',
			'name': 'Target Name',
		}

	def clean_diameters(self):
		data = self.cleaned_data['diameters']

		try:
			diameter_list = [int(x.strip()) for x in data.split(',') if x.strip()]
			return diameter_list

		except ValueError:
			raise forms.ValidationError("Please enter only numbers separated by commas.")

	def clean(self):
		cleaned_data = super().clean()
		rings = cleaned_data.get('rings')  # Changed from 'num_areas' to match your model
		diameters = cleaned_data.get('diameters')

		if rings is not None and diameters is not None:
			if len(diameters) != rings:
				raise forms.ValidationError(
					f"The number of diameters ({len(diameters)}) must match the number of rings ({rings})."
				)
		return cleaned_data

# class GameForm(forms.ModelForm):
# 	class Meta:
# 		model = Game
# 		fields = ['name', 'target', 'points_per_ring', 'sets', 'throws_per_set', 'spins_per_set']
# 		widgets = {
# 			'name': forms.TextInput(attrs={'placeholder': 'e.g., Backyard Practice'}),
# 			'points_per_ring': forms.TextInput(attrs={'placeholder':'[6, 18, 30]'}),
# 			'sets': forms.NumberInput(attrs={'min': 1}),
# 			'throws_per_set': forms.TextInput(attrs={'placeholder':'[3, 3, 3]'}),
# 			'spins_per_set': forms.TextInput(attrs={'placeholder':'[1, 1, 2]'}),
# 		}

class GameForm(forms.ModelForm):
	# Override JSONFields to use CharField for comma-separated input
	points_per_ring = forms.CharField(
		label='Points per Ring (ex: 5, 3, 1)',
		widget=forms.TextInput(attrs={'placeholder': '5, 3, 1'}),
		help_text="Points awarded from inner to outer ring"
	)
	throws_per_set = forms.CharField(
		label='Throws per Set (ex: 3, 3, 3)',
		widget=forms.TextInput(attrs={'placeholder': '3, 3, 3'})
	)
	spins_per_set = forms.CharField(
		label='Spins per Set (ex: 1, 1, 2)',
		widget=forms.TextInput(attrs={'placeholder': '1, 1, 2'})
	)

	class Meta:
		model = Game
		fields = ['name', 'target', 'points_per_ring', 'sets', 'throws_per_set', 'spins_per_set']

	def __init__(self, *args, **kwargs):
		user = kwargs.pop('user', None)
		super().__init__(*args, **kwargs)

		if user:
			self.fields['target'].queryset = Target.objects.filter(user=user)
		else:
			# OPTIONAL: If no user is passed, show nothing (safer)
			self.fields['target'].queryset = Target.objects.none()

		# Format existing data for the edit view
		if self.instance and self.instance.pk:
			if self.instance.points_per_ring:
				self.initial['points_per_ring'] = ", ".join(map(str, self.instance.points_per_ring))
			if self.instance.throws_per_set:
				self.initial['throws_per_set'] = ", ".join(map(str, self.instance.throws_per_set))
			if self.instance.spins_per_set:
				self.initial['spins_per_set'] = ", ".join(map(str, self.instance.spins_per_set))

	def clean_csv_to_list(self, field_name):
		"""Helper method to parse commas into a list of integers"""
		data = self.cleaned_data.get(field_name, '')
		try:
			data = data.replace('[', '').replace(']', '')
			return [int(x.strip()) for x in data.split(',') if x.strip()]
		except ValueError:
			raise forms.ValidationError(
				f"Invalid format for {field_name.replace('_', ' ')}. Use numbers and commas only.")

	def clean(self):
		cleaned_data = super().clean()

		# 1. Parse all comma-separated strings into lists
		points = self.clean_csv_to_list('points_per_ring')
		throws = self.clean_csv_to_list('throws_per_set')
		spins = self.clean_csv_to_list('spins_per_set')

		# Update cleaned_data with the actual lists
		cleaned_data['points_per_ring'] = points
		cleaned_data['throws_per_set'] = throws
		cleaned_data['spins_per_set'] = spins

		target = cleaned_data.get('target')
		sets_count = cleaned_data.get('sets')

		# 2. Validation: points_per_ring length == target rings
		if target and points:
			if len(points) != target.rings:
				self.add_error('points_per_ring',
							   f"Target '{target.name}' has {target.rings} rings. You provided {len(points)} values.")

		# 3. Validation: throws_per_set length == sets
		if sets_count is not None:
			if len(throws) != sets_count:
				self.add_error('throws_per_set',
							   f"Must have {sets_count} values (one for each set). You provided {len(throws)}.")

			# 4. Validation: spins_per_set length == sets
			if len(spins) != sets_count:
				self.add_error('spins_per_set',
							   f"Must have {sets_count} values (one for each set). You provided {len(spins)}.")

		return cleaned_data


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
