from django.conf import settings
from django.db import models
from .validate import validate_name
from django.core.validators import MinValueValidator, MaxValueValidator


class Target(models.Model):
	user = models.ForeignKey( settings.AUTH_USER_MODEL, on_delete=models.RESTRICT, related_name='targets')
	name = models.CharField(max_length=50, null=False, blank=False)
	shape = models.CharField(max_length=10, null=False, blank=False)
	rings = models.IntegerField(null=False, blank=False)
	diameters = models.JSONField(default=list)
	active = models.BooleanField(default=True)
	def __str__(self):
		return self.name

class Knife(models.Model):
	user = models.ForeignKey( settings.AUTH_USER_MODEL, on_delete=models.RESTRICT, related_name='knives')
	name = models.CharField(max_length=50, null=False, blank=False)
	brand = models.CharField(max_length=20, null=True, blank=True)
	length = models.CharField(max_length=10, null=True, blank=True)
	weight = models.CharField(max_length=10, null=True, blank=True)
	active = models.BooleanField(default=True)
	def __str__(self):
		return self.name

class Game(models.Model):
	user = models.ForeignKey( settings.AUTH_USER_MODEL, on_delete=models.RESTRICT, related_name='games')
	name = models.CharField(max_length=50, null=False, blank=False)
	target = models.ForeignKey( Target, on_delete=models.CASCADE, related_name='games')
	points_per_ring = models.JSONField(default=list)
	sets = models.IntegerField(null=False, blank=False)
	throws_per_set = models.JSONField(default=list)
	spins_per_set = models.JSONField(default=list)
	active = models.BooleanField(default=True)

	@property
	def max_points(self):
		if not self.points_per_ring or not self.throws_per_set:
			return 0
		best_ring = max(self.points_per_ring)
		total_throws = sum(self.throws_per_set)
		return best_ring * total_throws

	def __str__(self):
		return self.name


class Scoresheet(models.Model):
	user = models.ForeignKey( settings.AUTH_USER_MODEL, on_delete=models.RESTRICT, related_name='scoresheets')
	date_played = models.DateTimeField(auto_now_add=True)
	game = models.ForeignKey( Game, on_delete=models.RESTRICT, related_name='scoresheets')
	knife = models.ForeignKey( Knife, on_delete=models.RESTRICT, related_name='scoresheets')
	points = models.JSONField(default=list)
	active = models.BooleanField(default=True)

	@property
	def total_points(self):
		if not self.points:
			return 0
		return sum(self.points)

	@property
	def grade(self):
		if not self.points:
			return 0
		return self.total_points / self.game.max_points * 100

	def __str__(self):
		return f"{self.game.name} - {self.grade} - {self.date_played.date()}"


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