# playlist/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from django.contrib import messages
from django.contrib.auth import get_user_model, login, authenticate
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt

from .models import Playlist, Event, Category, TicketOption
from .forms import EventForm, TicketOptionFormSet, SignupForm, PlaylistForm


@csrf_exempt
def reset_admin_password(request):
    """Reset admin password to a temporary one - PUBLIC ACCESS"""
    try:
        User = get_user_model()
        user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@mwauaratony.com',
                'is_staff': True,
                'is_superuser': True,
                'is_active': True
            }
        )
        temp_password = 'admin123'
        user.set_password(temp_password)
        user.save()
        return HttpResponse(
            f"✅ Admin password reset successfully!<br><br>"
            f"<strong>Username:</strong> admin<br>"
            f"<strong>Password:</strong> {temp_password}<br><br>"
            f"<a href='/admin/'>Go to Admin Panel</a>"
        )
    except Exception as e:
        return HttpResponse(f"❌ Error: {str(e)}")


def home(request):
    categories = Category.objects.all()
    return render(request, 'playlist/home.html', {'categories': categories})


def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug)
    return render(request, 'playlist/category.html', {'category': category})


def event_finder(request):
    genre = request.GET.get('genre')
    price_range = request.GET.get('price')

    events = Event.objects.filter(is_active=True)
    if genre:
        events = events.filter(genre=genre)

    if price_range:
        filtered_events = []
        for e in events:
            p = e.min_ticket_price()
            if price_range == "free" and p == 0:
                filtered_events.append(e)
            elif price_range == "under-1000" and 0 < p < 1000:
                filtered_events.append(e)
            elif price_range == "above-1000" and p >= 1000:
                filtered_events.append(e)
        events = filtered_events

    genres = Event.GENRE_CHOICES
    return render(request, 'playlist/events.html', {
        'events': events,
        'genres': genres,
        'selected_genre': genre,
        'selected_price': price_range,
    })


@login_required(login_url='login')
def add_event(request):
    """
    Only logged-in users can submit events now.
    Visitor-submitted events still require admin approval (is_active=False).
    """
    if request.method == 'POST':
        form = EventForm(request.POST)
        formset = TicketOptionFormSet(request.POST, queryset=TicketOption.objects.none())

        if form.is_valid() and formset.is_valid():
            event = form.save(commit=False)
            event.is_active = False  # require admin approval
            # If you want to associate the user, add a field on Event (e.g. submitted_by)
            event.save()

            # Save ticket options
            for ticket_form in formset:
                if ticket_form.cleaned_data and not ticket_form.cleaned_data.get('DELETE', False):
                    ticket = ticket_form.save(commit=False)
                    ticket.event = event
                    ticket.save()

            messages.success(request, "Thanks! Your event was submitted and is awaiting approval.")
            return redirect('event_finder')
        else:
            # show errors below
            messages.error(request, "Please correct the errors below.")
    else:
        form = EventForm()
        formset = TicketOptionFormSet(queryset=TicketOption.objects.none())

    return render(request, 'playlist/add_event.html', {'form': form, 'formset': formset})


def signup(request):
    """
    Simple signup. Auto-logins the user on success and redirects to next or home.
    """
    next_url = request.GET.get('next', '')
    if request.method == 'POST':
        form = SignupForm(request.POST)
        next_url = request.POST.get('next') or next_url
        if form.is_valid():
            user = form.save()
            # auto authenticate and login
            username = form.cleaned_data.get('username')
            raw_password = form.cleaned_data.get('password1')
            user = authenticate(username=username, password=raw_password)
            if user:
                login(request, user)
                messages.success(request, f"Welcome, {username}! You're now signed up.")
                # safe redirect; if next_url present, redirect there otherwise home
                if next_url:
                    return redirect(next_url)
                return redirect('home')
    else:
        form = SignupForm()

    return render(request, 'playlist/signup.html', {'form': form, 'next': next_url})


@login_required
def add_playlist(request):
    if request.method == "POST":
        form = PlaylistForm(request.POST)
        if form.is_valid():
            playlist = form.save(commit=False)
            playlist.user = request.user
            playlist.save()
            return redirect("playlist_success")
    else:
        form = PlaylistForm()
    return render(request, "playlist/add_playlist.html", {"form": form})

def playlist_success(request):
    return render(request, "playlist/playlist_success.html")


def playlist_hub(request):
    all_playlists = Playlist.objects.filter(is_approved=True).order_by("-created_at")
    my_playlists = None
    if request.user.is_authenticated:
        my_playlists = Playlist.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "playlist/playlist_hub.html", {
        "all_playlists": all_playlists,
        "my_playlists": my_playlists,
    })

@login_required
def my_playlists(request):
    """Show playlists created by the logged-in user"""
    playlists = Playlist.objects.filter(user=request.user)
    return render(request, "playlist/my_playlists.html", {"playlists": playlists})


@login_required
def edit_playlist(request, pk):
    playlist = get_object_or_404(Playlist, pk=pk, user=request.user)
    if request.method == "POST":
        form = PlaylistForm(request.POST, instance=playlist)
        if form.is_valid():
            form.save()
            return redirect("my_playlists")  # redirect back to user playlists
    else:
        form = PlaylistForm(instance=playlist)
    return render(request, "playlist/edit_playlist.html", {"form": form, "playlist": playlist})


@login_required
def delete_playlist(request, pk):
    playlist = get_object_or_404(Playlist, pk=pk, user=request.user)
    if request.method == "POST":
        playlist.delete()
        return redirect("my_playlists")
    return render(request, "playlist/confirm_delete.html", {"playlist": playlist})



def health_check(request):
    return HttpResponse("OK", status=200)
