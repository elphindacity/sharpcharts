from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as GTL

def validate_name(value):
	if not value.isalpha():
		raise ValidationError(
			GTL(f"{value} is not a valid name."),params={"value":value},)

