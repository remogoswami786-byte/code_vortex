import datetime

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import (
    AttendanceStatusForm,
    EventForm,
    ParticipantForm,
    RoundForm,
)

from .models import Event, Participant, Round



def admin_login(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect("myadmin:dashboard")

    next_url = request.POST.get("next") or request.GET.get("next") or ""

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)

        if user is not None:
            if user.is_staff or user.is_superuser:
                login(request, user)
                if next_url and next_url.startswith("/"):
                    return redirect(next_url)
                return redirect("myadmin:dashboard")
            messages.error(request, "Only authorized organizers/staff can access the admin panel.")
        else:
            messages.error(request, "Invalid username or password.")

    return render(request, "myadmin/login.html", {"next": next_url})


def admin_logout(request):
    logout(request)
    messages.success(request, "You have been logged out.")
    return redirect("myadmin:login")







def _next_url(request, fallback):
    candidate = request.POST.get("next") or request.GET.get("next")
    if candidate and candidate.startswith("/"):
        return candidate
    return fallback

@login_required
def dashboard(request):
    user = request.user
    query = request.GET.get("q", "").strip()

    events_qs = Event.objects.prefetch_related("rounds", "participants")
    if query:
        events_qs = events_qs.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )

    live_events = list(events_qs.filter(status=Event.STATUS_LIVE))
    upcoming_events = list(events_qs.filter(status=Event.STATUS_UPCOMING))
    all_visible_events = live_events + upcoming_events

    # Match logged-in user against Participant records (safe fallback when no FK exists yet)
    name_candidates = {
        value.strip()
        for value in [user.get_full_name(), user.username]
        if value and value.strip()
    }
    if name_candidates:
        name_q = Q()
        for candidate in name_candidates:
            name_q |= Q(name__iexact=candidate)
        my_participations = list(
            Participant.objects.select_related("event").filter(name_q)
        )
    else:
        my_participations = []

    participated_count = sum(
        1 for p in my_participations if p.status == Participant.STATUS_PARTICIPATED
    )
    xp_points = participated_count * 100
    xp_bar_width = min(100, max(5, xp_points % 1000 // 10 or (100 if xp_points else 5)))

    context = {
        "search_query": query,
        "live_events": live_events[:6],
        "upcoming_events": upcoming_events[:6],
        "all_visible_events": all_visible_events[:10],
        "my_participations": my_participations,
        "upcoming_events_count": len(upcoming_events),
        "active_contests_count": len(live_events),
        "total_participations_count": len(my_participations),
        "certificates_count": participated_count,
        "xp_points": xp_points,
        "xp_bar_width": xp_bar_width,
        "roll_number": getattr(user, "username", ""),
        "semester": request.session.get("semester", "Semester -"),
    }
    return render(request, "myadmin/dashboard.html", context)

def events_list(request):
    status_filter = request.GET.get("status", "All")
    search = request.GET.get("q", "").strip()

    events_qs = Event.objects.prefetch_related("rounds", "participants")
    if status_filter in {
        Event.STATUS_UPCOMING,
        Event.STATUS_LIVE,
        Event.STATUS_COMPLETED,
    }:
        events_qs = events_qs.filter(status=status_filter)
    if search:
        events_qs = events_qs.filter(
            Q(name__icontains=search) | Q(description__icontains=search)
        )

    if request.method == "POST":
        form = EventForm(request.POST)
        if form.is_valid():
            event = form.save()
            round_count = form.cleaned_data.get("round_count") or 0
            default_status = (
                Round.STATUS_COMPLETED
                if event.status == Event.STATUS_COMPLETED
                else Round.STATUS_UPCOMING
            )
            for idx in range(1, round_count + 1):
                Round.objects.create(
                    event=event,
                    order=idx,
                    name=f"Round {idx}",
                    status=default_status,
                )
            messages.success(request, f'Event "{event.name}" created.')
            return redirect("myadmin:event_detail", pk=event.pk)
        messages.error(request, "Please fix the errors in the event form.")
    else:
        form = EventForm()

    context = {
        "active_nav": "events",
        "events": events_qs,
        "status_filter": status_filter,
        "search": search,
        "event_form": form,
        "participant_form": ParticipantForm(),
    }
    return render(request, "myadmin/events.html", context)


def event_edit(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if request.method == "POST":
        form = EventForm(request.POST, instance=event)
        if form.is_valid():
            form.save()
            messages.success(request, f'Event "{event.name}" updated.')
            return redirect("myadmin:event_detail", pk=event.pk)
        messages.error(request, "Please correct the event edit form.")
    else:
        form = EventForm(instance=event)

    return render(
        request,
        "myadmin/events.html",
        {
            "active_nav": "events",
            "events": Event.objects.prefetch_related("rounds", "participants"),
            "status_filter": "All",
            "search": "",
            "event_form": EventForm(),
            "edit_form": form,
            "editing_event": event,
            "participant_form": ParticipantForm(),
        },
    )


@require_POST
def event_delete(request, pk):
    event = get_object_or_404(Event, pk=pk)
    name = event.name
    event.delete()
    messages.success(request, f'Event "{name}" deleted.')
    return redirect(_next_url(request, "/myadmin/events/"))


def event_detail(request, pk):
    event = get_object_or_404(
        Event.objects.prefetch_related("rounds", "participants"), pk=pk
    )
    rounds = event.rounds.all()
    round_form = RoundForm(initial={"order": rounds.count() + 1})

    if request.method == "POST":
        action = request.POST.get("action", "update_event")
        if action == "add_round":
            round_form = RoundForm(request.POST)
            if round_form.is_valid():
                round_obj = round_form.save(commit=False)
                round_obj.event = event
                round_obj.save()
                messages.success(request, f'Round "{round_obj.name}" added.')
                return redirect("myadmin:event_detail", pk=event.pk)
            messages.error(request, "Could not add round. Check the form fields.")
        else:
            event_form = EventForm(request.POST, instance=event)
            if event_form.is_valid():
                event_form.save()
                messages.success(request, "Event details updated.")
                return redirect("myadmin:event_detail", pk=event.pk)
            messages.error(request, "Could not update event details.")
    else:
        event_form = EventForm(instance=event)

    context = {
        "active_nav": "events",
        "event": event,
        "rounds": rounds,
        "event_form": event_form,
        "round_form": round_form,
        "participant_form": ParticipantForm(initial={"event": event}),
    }
    return render(request, "myadmin/event_details.html", context)


@require_POST
def round_update(request, pk, round_pk):
    event = get_object_or_404(Event, pk=pk)
    round_obj = get_object_or_404(Round, pk=round_pk, event=event)

    if request.POST.get("cycle") == "1":
        round_obj.status = round_obj.next_status
        round_obj.save()
        messages.success(request, f'"{round_obj.name}" moved to {round_obj.status}.')
        return redirect("myadmin:event_detail", pk=event.pk)

    form = RoundForm(request.POST, instance=round_obj)
    if form.is_valid():
        form.save()
        messages.success(request, f'Round "{round_obj.name}" updated.')
    else:
        messages.error(request, "Invalid round update.")
    return redirect("myadmin:event_detail", pk=event.pk)


@require_POST
def round_delete(request, pk, round_pk):
    event = get_object_or_404(Event, pk=pk)
    round_obj = get_object_or_404(Round, pk=round_pk, event=event)
    name = round_obj.name
    round_obj.delete()
    messages.success(request, f'Round "{name}" deleted.')
    return redirect("myadmin:event_detail", pk=event.pk)


def participants_list(request):
    search = request.GET.get("q", "").strip()
    event_filter = request.GET.get("event", "All")
    status_filter = request.GET.get("status", "All")

    qs = Participant.objects.select_related("event")
    if event_filter and event_filter != "All":
        qs = qs.filter(event_id=event_filter)
    if status_filter in {
        Participant.STATUS_PARTICIPATED,
        Participant.STATUS_NOT_JOINED,
    }:
        qs = qs.filter(status=status_filter)
    if search:
        qs = qs.filter(
            Q(name__icontains=search)
            | Q(team__icontains=search)
            | Q(college__icontains=search)
        )

    if request.method == "POST":
        form = ParticipantForm(request.POST)
        if form.is_valid():
            participant = form.save()
            messages.success(request, f'Added "{participant.name}".')
            return redirect("myadmin:participants")
        messages.error(request, "Please fix the participant form errors.")
    else:
        form = ParticipantForm()

    context = {
        "active_nav": "participants",
        "participants": qs,
        "events": Event.objects.all(),
        "search": search,
        "event_filter": event_filter,
        "status_filter": status_filter,
        "participant_form": form,
        "event_form": EventForm(),
    }
    return render(request, "myadmin/participants.html", context)


@require_POST
def participant_delete(request, pk):
    participant = get_object_or_404(Participant, pk=pk)
    name = participant.name
    participant.delete()
    messages.success(request, f'Removed "{name}".')
    return redirect(_next_url(request, "/myadmin/participants/"))


@require_POST
def participant_toggle_attendance(request, pk):
    participant = get_object_or_404(Participant, pk=pk)
    requested_status = request.POST.get("status")
    if requested_status in {
        Participant.STATUS_PARTICIPATED,
        Participant.STATUS_NOT_JOINED,
    }:
        participant.status = requested_status
    else:
        participant.status = (
            Participant.STATUS_NOT_JOINED
            if participant.status == Participant.STATUS_PARTICIPATED
            else Participant.STATUS_PARTICIPATED
        )
    participant.save()
    messages.success(
        request, f'Attendance for {participant.name}: {participant.status}.'
    )
    return redirect(_next_url(request, "/myadmin/attendance/"))


def attendance_view(request):
    event_filter = request.GET.get("event", "All")
    events = Event.objects.all()

    qs = Participant.objects.select_related("event")
    selected_event = None
    if event_filter and event_filter != "All":
        selected_event = get_object_or_404(Event, pk=event_filter)
        qs = qs.filter(event=selected_event)

    present_members = qs.filter(status=Participant.STATUS_PARTICIPATED)
    absent_members = qs.filter(status=Participant.STATUS_NOT_JOINED)

    total_count = qs.count()
    present_count = present_members.count()
    absent_count = absent_members.count()
    attendance_pct = round((present_count / total_count) * 100) if total_count else 0

    context = {
        "active_nav": "attendance",
        "events": events,
        "event_filter": event_filter,
        "selected_event": selected_event,
        "present_members": present_members,
        "absent_members": absent_members,
        "total_count": total_count,
        "present_count": present_count,
        "absent_count": absent_count,
        "attendance_pct": attendance_pct,
        "status_form": AttendanceStatusForm(),
        "event_form": EventForm(),
        "participant_form": ParticipantForm(),
    }
    return render(request, "myadmin/attendance.html", context)


@require_POST
def load_demo_data(request):
    if Event.objects.exists():
        messages.info(request, "Database already has events; demo seed skipped.")
        return redirect("myadmin:dashboard")

    ev1 = Event.objects.create(
        name="Code Vortex Hackathon",
        date=datetime.date(2026, 12, 28),
        status=Event.STATUS_LIVE,
        description="24-hour flagship coding sprint.",
    )
    Round.objects.bulk_create(
        [
            Round(event=ev1, order=1, name="Round 1: Idea Pitch", status=Round.STATUS_COMPLETED),
            Round(event=ev1, order=2, name="Round 2: Prototype", status=Round.STATUS_LIVE),
            Round(event=ev1, order=3, name="Round 3: Grand Finale", status=Round.STATUS_UPCOMING),
        ]
    )

    ev2 = Event.objects.create(
        name="Algorithm Blitz",
        date=datetime.date(2027, 1, 5),
        status=Event.STATUS_UPCOMING,
        description="Competitive programming challenge.",
    )
    Round.objects.bulk_create(
        [
            Round(event=ev2, order=1, name="Round 1: Speed Coding", status=Round.STATUS_UPCOMING),
            Round(event=ev2, order=2, name="Round 2: Finals", status=Round.STATUS_UPCOMING),
        ]
    )

    Participant.objects.bulk_create(
        [
            Participant(name="Aarav Sharma", team="Team Vortex", college="SRGI Jabalpur", event=ev1, status=Participant.STATUS_PARTICIPATED),
            Participant(name="Priya Verma", team="Team Alpha", college="SRGI Jabalpur", event=ev1, status=Participant.STATUS_PARTICIPATED),
            Participant(name="Rohan Patel", team="Team Vortex", college="SRGI Jabalpur", event=ev1, status=Participant.STATUS_NOT_JOINED),
            Participant(name="Sneha Gupta", team="Byte Ninjas", college="JEC Jabalpur", event=ev2, status=Participant.STATUS_PARTICIPATED),
        ]
    )
    messages.success(request, "Demo events, rounds, and participants loaded into SQLite.")
    return redirect("myadmin:dashboard")