from django.shortcuts import render,redirect
from django.http import HttpResponse,HttpResponseForbidden,HttpResponseRedirect,HttpResponseBadRequest
from dashboard import models
from dashboard.models import movie,show,theatre,screen,User
from django.views.generic import DetailView,ListView,TemplateView,UpdateView,DeleteView
from django.db import connection
from django.contrib.auth.forms import UserCreationForm
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin,PermissionRequiredMixin
from django.db.models import Q
from django.contrib import messages
from main.models import TicketsForm,booking
from datetime import datetime, timedelta
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout


# Create your views here.

def index(request):
    # Fetch required data from the database
    slider_images = movie.objects.raw('SELECT id, slideshow_image FROM dashboard_movie ORDER BY id DESC LIMIT 4')
    thumbnail_images = movie.objects.raw('SELECT id, thumbnail_image FROM dashboard_movie ORDER BY id DESC LIMIT 8')
    trailers = movie.objects.raw('SELECT id, trailer FROM dashboard_movie ORDER BY id DESC LIMIT 6')

    # Extract trailer video IDs and ensure they are non-empty
    trailer_ids = [tr.trailer for tr in trailers if tr.trailer]

    return render(request, 'main/index.html', {
        'slider_images': slider_images,
        'thumbnail_images': thumbnail_images,
        'trailers': trailer_ids,
    })

class admin(ListView) :
    context_object_name = 'admin'
    model = models.movie
    template_name = 'dashboard/layout.html'

class movies(ListView) :
    context_object_name = 'movie'
    model = models.movie
    template_name = 'main/movie-view.html'
    
class movie_view(LoginRequiredMixin,PermissionRequiredMixin,ListView) :
    context_object_name = 'movie'
    model = models.movie
    template_name = 'dashboard/movie_view.html'
    login_url = 'login:user_login'
    permission_required = 'dashboard.movie.can_view_movie'


class movie_detail_view(DetailView) :
    context_object_name = 'movie'
    model = models.movie
    template_name = 'main/movie-details-view.html'

class movie_booking_theatre(DetailView) :
    context_object_name = 'movie'
    model = models.movie
    template_name = 'main/movie-booking-theatre.html'


class show_details(LoginRequiredMixin,DetailView) :

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)    
        context['form'] = TicketsForm
        show_id = self.kwargs['pk']
        Show = show.objects.get(pk=show_id)
        context['tickets_booked'] = booking.objects.filter(show=Show)
        return context

    context_object_name = 'show'
    model = models.show
    template_name = 'main/booking-page.html'



class account(LoginRequiredMixin,DetailView) :
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_id = self.kwargs['pk']
        username = self.kwargs['user']
        u = User.objects.get(pk=user_id)
        context['tickets_booked'] = booking.objects.filter(user=u)
        if u.username == username :
            context['test'] = username
            return context
    context_object_name = 'user'
    model = models.User
    template_name = 'main/account.html'


class account_update(LoginRequiredMixin,UpdateView) :
    context_object_name = 'user'
    model = models.User
    fields = ['username','first_name','last_name','email',]
    template_name = 'main/account_form.html'
    success_url = reverse_lazy('main:index')

class account_delete(LoginRequiredMixin,DeleteView) :
    context_object_name = 'user'
    model = models.User
    template_name = 'main/user_confirm_delete.html'
    success_url = reverse_lazy('main:index')

def user_signup(request) :
    if request.method == 'POST' :
        form = UserCreationForm(request.POST)
        if form.is_valid() : 
            user = form.save()
            return redirect('main:index')
    else :
        form = UserCreationForm()
    return render(request,'main/signup.html',{'form':form})


def search(request) :
    if request.method == 'POST' :
        search_query = request.POST['search']

        if search_query :
            result = movie.objects.filter(Q(name__icontains=search_query) | Q(hero__icontains=search_query) | Q(heroine__icontains=search_query))

            if result :
                return render(request,'main/search.html',{'results':result,'search_query' : search_query})
            else :
                messages.error(request,'Sorry no results found')
        else :
            return HttpResponseRedirect('/')

    return render(request,'main/search.html')

def paycon(request):
    return render(request,"paycon.html")

# class booked(LoginRequiredMixin,DetailView) :
#     context_object_name = 'show'
#     model = models.show
#     template_name = 'main/confirm_movie.html'





def cancel_ticket(request,pk=None) :
    Ticket = booking.objects.get(pk=pk)
    Ticket.delete()
    return redirect('main:index')

def custom_logout(request):
    logout(request)
    return redirect('login')

from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth.decorators import login_required
from .models import booking, show, User
#from .forms import TicketsForm

@login_required
def book_ticket(request, pk=None, id=None):
    if request.method == 'POST':
        data = TicketsForm(request.POST)
        if data.is_valid():
            Booking = data.save(commit=False)  # Save form data without committing

            # Fetch the Show and User objects
            Show = get_object_or_404(show, pk=pk)
            user = get_object_or_404(User, pk=id)
            Booking.show = Show
            Booking.user = user

            # Swap row and column if necessary
            Booking.row_num, Booking.col_num = Booking.col_num, Booking.row_num

            # Validate the ticket number after swapping
            if (
                Booking.row_num <= 0 or Booking.col_num <= 0 or
                Booking.row_num > Show.screen.no_of_rows or
                Booking.col_num > Show.screen.no_of_columns
            ):
                return HttpResponseBadRequest("Invalid ticket number.")

            # Manage session key
            if not request.session.session_key:
                request.session.save()
            Booking.session = request.session.session_key

            # Check if the ticket is already booked
            try:
                existing_tix = booking.objects.get(
                    row_num=Booking.row_num,
                    col_num=Booking.col_num,
                    show=Show
                )
                if existing_tix.session == Booking.session and existing_tix.status == 1:
                    existing_tix.delete()  # Delete if reserved by the same user
                else:
                    return HttpResponseBadRequest("This ticket has already been reserved.")
            except booking.DoesNotExist:
                pass  # No existing booking, proceed

            # Mark ticket as "reserved" (status = 0) and save
            Booking.status = 0  # Reserved status
            Booking.save()

            # Redirect to payment page
            return redirect('main:payment', pk=pk)
        else:
            return HttpResponseBadRequest("Invalid form submission.")
    return HttpResponseBadRequest("Invalid request method.")

@login_required
def payment(request, pk):
    # Retrieve the show details for payment page
    Show = get_object_or_404(show, pk=pk)

    if request.method == 'POST':
        # Process payment details (basic validation)
        payment_method = request.POST.get('payment_method')
        card_number = request.POST.get('card_number')
        expiry_date = request.POST.get('expiry_date')
        cvv = request.POST.get('cvv')

        if not payment_method or not card_number or not expiry_date or not cvv:
            return HttpResponseBadRequest("Invalid payment details.")

        # After payment success, redirect to booking confirmation
        return redirect('main:booked', pk=pk)

    # Render the payment form
    return render(request, "main/payment.html", {'show': Show})

@login_required
def booked(request, pk):
    # Finalize the booking after payment confirmation
    Show = get_object_or_404(show, pk=pk)

    try:
        # Retrieve the reserved booking (status = 0) by session
        Booking = booking.objects.get(show=Show, session=request.session.session_key, status=0)
        Booking.status = 1  # Mark as confirmed
        Booking.save()
    except booking.DoesNotExist:
        return HttpResponseBadRequest("No reserved booking found.")

    # Render the confirmation page
    return render(request, "main/confirm_movie.html", {'show': Show})
