from django.shortcuts import redirect

def authenticated_user(func):
	def wrapper_func(request, *args, **kwargs):
		if request.user.is_authenticated:
			return redirect('homepage')
		else:
			return func(request, *args, **kwargs)
	return wrapper_func

from django.http import HttpResponse
def allowed_user(allowed_groups=[]):
	def inner(func):
		def wrapper_func(request, *args, **kwargs):
			group = None
			if request.user.groups.exists():
				group = request.user.groups.all()[0].name
			if group in allowed_groups:
				return func(request, *args, **kwargs)
			else:
				return HttpResponse('You are not authorized to access this page')
		return wrapper_func
	return inner

