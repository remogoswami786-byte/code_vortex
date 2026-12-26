from django.db import models


class Event(models.Model):
    STATUS_UPCOMING = "Upcoming"
    STATUS_LIVE = "Live Now"
    STATUS_COMPLETED = "Completed"

    STATUS_CHOICES = [
        (STATUS_UPCOMING, "Upcoming"),
        (STATUS_LIVE, "Live Now"),
        (STATUS_COMPLETED, "Completed"),
    ]

    name = models.CharField(max_length=160)
    date = models.DateField()
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_UPCOMING,
    )
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-created_at"]

    def __str__(self):
        return self.name

    @property
    def participated_count(self):
        return self.participants.filter(status=Participant.STATUS_PARTICIPATED).count()

    @property
    def total_participants_count(self):
        return self.participants.count()

    @property
    def attendance_percentage(self):
        total = self.total_participants_count
        if total == 0:
            return 0
        return round((self.participated_count / total) * 100)


class Round(models.Model):
    STATUS_UPCOMING = "Upcoming"
    STATUS_LIVE = "Live Now"
    STATUS_COMPLETED = "Completed"

    STATUS_CHOICES = [
        (STATUS_UPCOMING, "Upcoming"),
        (STATUS_LIVE, "Live Now"),
        (STATUS_COMPLETED, "Completed"),
    ]

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="rounds")
    order = models.PositiveIntegerField(default=1)
    name = models.CharField(max_length=140)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_UPCOMING,
    )

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.event.name} - {self.name}"

    @property
    def next_status(self):
        order = [self.STATUS_UPCOMING, self.STATUS_LIVE, self.STATUS_COMPLETED]
        if self.status not in order:
            return self.STATUS_UPCOMING
        return order[(order.index(self.status) + 1) % len(order)]


class Participant(models.Model):
    STATUS_PARTICIPATED = "Participated"
    STATUS_NOT_JOINED = "Not Joined"

    STATUS_CHOICES = [
        (STATUS_PARTICIPATED, "Participated"),
        (STATUS_NOT_JOINED, "Not Joined"),
    ]

    name = models.CharField(max_length=140)
    team = models.CharField(max_length=140, blank=True)
    college = models.CharField(max_length=160, blank=True)
    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name="participants",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_NOT_JOINED,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name", "id"]

    def __str__(self):
        return f"{self.name} ({self.event.name})"