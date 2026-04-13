from django.conf import settings
from django.db import models
from .validate import validate_name
from django.core.validators import MinValueValidator, MaxValueValidator

# class book(models.Model):
# 	author = models.CharField(max_length=50, null=False, blank=False)
# 	title = models.CharField(max_length=100, null=False, blank=False)
# 	desc = models.CharField(max_length=200, null=False, blank=False)
# 	date = models.DateField(null=False, blank=False)
# 	username = models.CharField(max_length=20, validators=[validate_name])
# 	bookid = models.IntegerField(validators=[MinValueValidator(100), MaxValueValidator(9999)]) # unique=True
# 	def __str__(self):
# 		return str(self.author)+" : "+str(self.title)

class Target(models.Model):
	user = models.ForeignKey( settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='targets')
	name = models.CharField(max_length=50, null=False, blank=False)
	shape = models.CharField(max_length=10, null=False, blank=False)
	rings = models.IntegerField(null=False, blank=False)
	diameters = models.JSONField(default=list)
	def __str__(self):
		return self.name + " (" + str(self.rings) + "rings)"

class Knife(models.Model):
	user = models.ForeignKey( settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='knives')
	name = models.CharField(max_length=50, null=False, blank=False)
	brand = models.CharField(max_length=20, null=True, blank=True)
	length = models.CharField(max_length=10, null=True, blank=True)
	weight = models.CharField(max_length=10, null=True, blank=True)
	def __str__(self):
		return self.name

class Game(models.Model):
	user = models.ForeignKey( settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='games')
	name = models.CharField(max_length=50, null=False, blank=False)
	target = models.ForeignKey( Target, on_delete=models.CASCADE, related_name='games')
	points_per_ring = models.JSONField(default=list)
	sets = models.IntegerField(null=False, blank=False)
	throws_per_set = models.JSONField(default=list)
	spins_per_set = models.JSONField(default=list)
	def __str__(self):
		return self.name


class Scoresheet(models.Model):
	user = models.ForeignKey( settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='scoresheets')
	date_played = models.DateTimeField(auto_now_add=True)
	game = models.ForeignKey( Game, on_delete=models.CASCADE, related_name='scoresheets')
	knife = models.ForeignKey( Knife, on_delete=models.CASCADE, related_name='scoresheets')
	points = models.JSONField(default=list)
	def __str__(self):
		return f"{self.game.name} - {sum(self.points)} - {self.date_played.date()}"


# class Throw(models.Model):
# 	session = models.ForeignKey(Session, related_name='throws', on_delete=models.CASCADE)
#
# 	# Tracking the sequence
# 	set_index = models.PositiveIntegerField()
# 	throw_index = models.PositiveIntegerField()
#
# 	# The actual data points for your stats
# 	score = models.IntegerField()
# 	target_size = models.FloatField(help_text="Size in cm/inches")
# 	distance = models.FloatField(help_text="Distance from target")
# 	is_hit = models.BooleanField(default=False)  # Easy for "hitrate" stats
#
# 	class Meta:
# 		ordering = ['set_index', 'throw_index']