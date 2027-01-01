from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin, UserPassesTestMixin
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.generic import CreateView, DeleteView, DetailView, ListView, TemplateView

from rooms.models import RoomType

from .forms import BookingForm, ReviewForm
from .models import Booking, Review


class BookingCreateView(PermissionRequiredMixin, CreateView):
    form_class = BookingForm
    template_name = 'bookings/booking_form.html'
    permission_required = 'bookings.add_booking'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['room_type'] = get_object_or_404(RoomType, slug=self.kwargs['slug'])
        return context

    def form_valid(self, form):
        room_type = get_object_or_404(RoomType, slug=self.kwargs['slug'])
        check_in = form.cleaned_data['check_in']
        check_out = form.cleaned_data['check_out']
        guests = form.cleaned_data['guests']

        if guests < 1 or guests > room_type.capacity:
            form.add_error('guests', f'This room is for 1-{room_type.capacity} guests.')
            return self.form_invalid(form)

        busy = Booking.objects.filter(check_in__lt=check_out, check_out__gt=check_in)
        busy = busy.exclude(status='cancelled').values('room')
        room = room_type.rooms.exclude(status='repair').exclude(pk__in=busy).first()
        if not room:
            form.add_error(None, 'No free rooms for these dates.')
            return self.form_invalid(form)

        form.instance.room = room
        form.instance.guest = self.request.user
        booking = form.save()
        return redirect('booking-detail', booking.code)


class MyBookingsView(LoginRequiredMixin, ListView):
    template_name = 'bookings/my_bookings.html'
    paginate_by = 10

    def get_queryset(self):
        bookings = self.request.user.bookings.select_related('room__room_type').order_by('-created_at')
        tab = self.request.GET.get('tab')

        if tab == 'cancelled':
            return bookings.filter(status='cancelled')
        if tab == 'past':
            return bookings.filter(status='checked_out')
        return bookings.exclude(status='cancelled').exclude(status='checked_out')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tab'] = self.request.GET.get('tab', 'upcoming')
        return context


def get_buttons(user, booking):
    today = timezone.localdate()
    buttons = {}

    if booking.status == 'pending' and user.has_perm('bookings.change_booking'):
        buttons['confirmed'] = 'Confirm'
        buttons['cancelled'] = 'Reject'
    if booking.status in ['pending', 'confirmed'] and booking.guest == user and today < booking.check_in:
        buttons['cancelled'] = 'Cancel'
    if booking.status == 'confirmed' and user.has_perm('bookings.check_in_guest') and today >= booking.check_in:
        buttons['checked_in'] = 'Check in'
    if booking.status == 'checked_in' and user.has_perm('bookings.check_in_guest'):
        buttons['checked_out'] = 'Check out'
    return buttons


def can_review(user, room_type):
    if room_type.is_deleted or not user.has_perm('bookings.add_review'):
        return False
    stayed = Booking.objects.filter(guest=user, room__room_type=room_type, status='checked_out').exists()
    written = Review.all_objects.filter(guest=user, room_type=room_type).exists()
    return stayed and not written


class BookingDetailView(LoginRequiredMixin, DetailView):
    template_name = 'bookings/booking_detail.html'
    slug_field = 'code'
    slug_url_kwarg = 'code'

    def get_queryset(self):
        bookings = Booking.objects.select_related('guest', 'room__room_type')
        if self.request.user.has_perm('bookings.view_all_bookings'):
            return bookings
        return bookings.filter(guest=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        booking = self.object
        context['discount'] = booking.nights * booking.price_per_night - booking.total_price
        context['buttons'] = get_buttons(self.request.user, booking)
        if booking.status == 'checked_out':
            context['can_review'] = can_review(self.request.user, booking.room.room_type)
        return context


@login_required
def booking_status(request, code):
    booking = get_object_or_404(Booking, code=code)

    if request.method == 'POST':
        status = request.POST.get('status')
        if status not in get_buttons(request.user, booking):
            return render(request, '403.html', status=403)

        booking.status = status
        booking.save()

        if status == 'checked_in':
            booking.room.status = 'occupied'
            booking.room.save()
        elif status == 'checked_out':
            booking.room.status = 'cleaning'
            booking.room.save()

    return redirect('booking-detail', code)


class ReceptionView(PermissionRequiredMixin, TemplateView):
    template_name = 'bookings/reception.html'
    permission_required = 'bookings.view_all_bookings'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.localdate()
        bookings = Booking.objects.select_related('guest', 'room', 'room__room_type')
        context['arrivals'] = bookings.filter(status='confirmed', check_in=today)
        context['departures'] = bookings.filter(status='checked_in', check_out=today)
        context['in_hotel'] = bookings.filter(status='checked_in').order_by('check_out')
        context['waiting'] = bookings.filter(status='pending').order_by('created_at')
        return context


class BookingListView(PermissionRequiredMixin, ListView):
    model = Booking
    template_name = 'bookings/booking_list.html'
    permission_required = 'bookings.view_all_bookings'
    paginate_by = 15

    def get_queryset(self):
        bookings = super().get_queryset().select_related('guest', 'room', 'room__room_type')
        status = self.request.GET.get('status', '')
        room_type = self.request.GET.get('room_type', '')
        date_from = self.request.GET.get('date_from', '')
        date_to = self.request.GET.get('date_to', '')
        q = self.request.GET.get('q', '').strip()

        if status:
            bookings = bookings.filter(status=status)
        if room_type.isdigit():
            bookings = bookings.filter(room__room_type_id=room_type)
        if q:
            bookings = bookings.filter(Q(code__icontains=q) | Q(guest__username__icontains=q))
        try:
            if date_from:
                bookings = bookings.filter(check_in__gte=date_from)
            if date_to:
                bookings = bookings.filter(check_in__lte=date_to)
        except ValidationError:
            pass
        return bookings.order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        params = self.request.GET.copy()
        params.pop('page', None)
        context['query'] = params.urlencode()
        context['room_types'] = RoomType.objects.order_by('name')
        return context


class ReviewCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    form_class = ReviewForm
    template_name = 'bookings/review_form.html'

    def test_func(self):
        room_type = get_object_or_404(RoomType, slug=self.kwargs['slug'])
        return can_review(self.request.user, room_type)

    def form_valid(self, form):
        room_type = get_object_or_404(RoomType, slug=self.kwargs['slug'])
        form.instance.room_type = room_type
        form.instance.guest = self.request.user
        form.save()
        return redirect('roomtype-detail', room_type.slug)


class OwnerOrPermMixin(UserPassesTestMixin):
    owner_field = 'guest'
    permission = ''

    def test_func(self):
        obj = self.get_object()
        return getattr(obj, self.owner_field) == self.request.user or self.request.user.has_perm(self.permission)


class ReviewDeleteView(LoginRequiredMixin, OwnerOrPermMixin, DeleteView):
    model = Review
    template_name = 'bookings/review_delete.html'
    permission = 'bookings.delete_review'

    def form_valid(self, form):
        self.object.delete()
        return redirect('roomtype-detail', self.object.room_type.slug)


@login_required
@permission_required('bookings.delete_review', raise_exception=True)
def review_restore(request, pk):
    review = get_object_or_404(Review.all_objects, pk=pk, is_deleted=True)
    if request.method == 'POST':
        review.restore()
    return redirect('trash')
