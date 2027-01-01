from django.contrib.auth.mixins import PermissionRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, UpdateView

from .forms import RoomTypeForm
from .models import RoomType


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
