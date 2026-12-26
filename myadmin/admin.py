from django.contrib import admin
from .models import Event, Participant, Round


class RoundInline(admin.TabularInline):
    model = Round
    extra = 1


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("name", "date", "status", "created_at")
    list_filter = ("status", "date")
    search_fields = ("name", "description")
    inlines = [RoundInline]


@admin.register(Round)
class RoundAdmin(admin.ModelAdmin):
    list_display = ("name", "event", "order", "status")
    list_filter = ("status", "event")
    search_fields = ("name", "event__name")


@admin.register(Participant)
class ParticipantAdmin(admin.ModelAdmin):
    list_display = ("name", "team", "college", "event", "status")
    list_filter = ("status", "event")
    search_fields = ("name", "team", "college", "event__name")