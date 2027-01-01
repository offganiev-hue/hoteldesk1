from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.db.models import Avg, ProtectedError, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from bookings.forms import BookingForm, ReviewForm
from bookings.models import Booking, Review
from bookings.views import can_review

from .forms import RoomForm, RoomTypeForm
from .models import Room, RoomType


class HomeView(ListView):
    model = RoomType
    template_name = 'rooms/home.html'
    paginate_by = 9

    def get_queryset(self):
        queryset = super().get_queryset().annotate(
            avg_rating=Avg('reviews__rating', filter=Q(reviews__is_deleted=False))
        )
        guests = self.request.GET.get('guests', '').strip()
        max_price = self.request.GET.get('max_price', '').strip()
        sort = self.request.GET.get('sort', '')

        if guests.isdigit():
            queryset = queryset.filter(capacity__gte=guests)
        if max_price.isdigit():
            queryset = queryset.filter(price_per_night__lte=max_price)

        if sort == 'cheap':
            return queryset.order_by('price_per_night', 'name')
        if sort == 'expensive':
            return queryset.order_by('-price_per_night', 'name')
        if sort == 'best':
            return queryset.order_by('-avg_rating', 'name')
        return queryset.order_by('name')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        params = self.request.GET.copy()
        params.pop('page', None)
        context['query'] = params.urlencode()
        return context


class RoomTypeDetailView(DetailView):
    model = RoomType
    template_name = 'rooms/roomtype_detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        reviews = self.object.reviews.select_related('guest').order_by('-created_at')
        context['reviews'] = reviews
        context['avg_rating'] = reviews.aggregate(avg=Avg('rating'))['avg']
        context['rooms_count'] = self.object.rooms.count()
        context['form'] = BookingForm()
        context['can_review'] = can_review(self.request.user, self.object)
        context['review_form'] = ReviewForm()
        return context


class RoomTypeCreateView(PermissionRequiredMixin, CreateView):
    model = RoomType
    form_class = RoomTypeForm
    template_name = 'rooms/roomtype_form.html'
    permission_required = 'rooms.add_roomtype'
    success_url = reverse_lazy('home')


class RoomTypeUpdateView(PermissionRequiredMixin, UpdateView):
    model = RoomType
    form_class = RoomTypeForm
    template_name = 'rooms/roomtype_form.html'
    permission_required = 'rooms.change_roomtype'
    success_url = reverse_lazy('home')


class RoomTypeDeleteView(PermissionRequiredMixin, DeleteView):
    model = RoomType
    template_name = 'rooms/roomtype_delete.html'
    permission_required = 'rooms.delete_roomtype'
    success_url = reverse_lazy('home')

    def form_valid(self, form):
        if self.object.rooms.exists():
            form.add_error(None, 'This room type has rooms. You can not delete it.')
            return self.form_invalid(form)
        return super().form_valid(form)


class RoomBoardView(PermissionRequiredMixin, ListView):
    template_name = 'rooms/room_board.html'
    permission_required = 'bookings.view_all_bookings'

    def get_queryset(self):
        return Room.objects.select_related('room_type').order_by('floor', 'number')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['room_types'] = RoomType.objects.prefetch_related('rooms').order_by('name')
        context['stays'] = Booking.objects.filter(status='checked_in').select_related('guest')
        return context


class RoomCreateView(PermissionRequiredMixin, CreateView):
    model = Room
    form_class = RoomForm
    template_name = 'rooms/room_form.html'
    permission_required = 'rooms.add_room'
    success_url = reverse_lazy('room-board')


class RoomUpdateView(PermissionRequiredMixin, UpdateView):
    model = Room
    form_class = RoomForm
    template_name = 'rooms/room_form.html'
    permission_required = 'rooms.add_room'
    success_url = reverse_lazy('room-board')


class RoomDeleteView(PermissionRequiredMixin, DeleteView):
    model = Room
    template_name = 'rooms/room_delete.html'
    permission_required = 'rooms.delete_room'
    success_url = reverse_lazy('room-board')


@login_required
@permission_required('rooms.change_room', raise_exception=True)
def room_status(request, pk):
    room = get_object_or_404(Room, pk=pk)

    if request.method == 'POST':
        status = request.POST.get('status')
        if room.status == 'cleaning' and status == 'free':
            room.status = 'free'
        elif room.status == 'free' and status == 'repair':
            room.status = 'repair'
        elif room.status == 'repair' and status == 'free':
            room.status = 'free'
        else:
            return render(request, '403.html', status=403)
        room.save()

    return redirect('room-board')


class TrashView(PermissionRequiredMixin, ListView):
    template_name = 'rooms/trash.html'
    permission_required = 'rooms.add_roomtype'
    paginate_by = 10

    def get_queryset(self):
        tab = self.request.GET.get('tab')
        if tab == 'rooms':
            items = Room.all_objects.select_related('room_type')
        elif tab == 'reviews':
            items = Review.all_objects.select_related('guest', 'room_type')
        else:
            items = RoomType.all_objects.all()
        return items.filter(is_deleted=True).order_by('-deleted_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tab'] = self.request.GET.get('tab', 'roomtypes')
        return context


@login_required
@permission_required('rooms.delete_roomtype', raise_exception=True)
def roomtype_restore(request, pk):
    room_type = get_object_or_404(RoomType.all_objects, pk=pk, is_deleted=True)
    if request.method == 'POST':
        room_type.restore()
    return redirect('trash')


@login_required
@permission_required('rooms.delete_room', raise_exception=True)
def room_restore(request, pk):
    room = get_object_or_404(Room.all_objects, pk=pk, is_deleted=True)
    if request.method == 'POST' and not room.room_type.is_deleted:
        room.restore()
    return redirect('trash')


@login_required
def delete_forever(request, model, pk):
    if not request.user.is_superuser:
        return render(request, '403.html', status=403)

    if model == 'roomtype':
        items = RoomType.all_objects
    elif model == 'room':
        items = Room.all_objects
    elif model == 'review':
        items = Review.all_objects
    else:
        return redirect('trash')

    item = get_object_or_404(items, pk=pk, is_deleted=True)
    if request.method == 'POST':
        try:
            item.hard_delete()
        except ProtectedError:
            return render(request, 'rooms/delete_error.html', {'item': item})
    return redirect('trash')
