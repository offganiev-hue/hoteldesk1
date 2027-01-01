from django.contrib.auth.mixins import PermissionRequiredMixin
from django.db.models import Avg, Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from bookings.forms import BookingForm

from .forms import RoomTypeForm
from .models import RoomType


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
