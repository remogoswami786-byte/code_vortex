from django import forms
from .models import Event, Participant, Round


INPUT_CLASS = (
    "w-full px-3.5 py-2 text-sm rounded-lg border border-[#E6E8F0] "
    "bg-white focus:outline-none focus:border-[#3B1E66]"
)


class EventForm(forms.ModelForm):
    round_count = forms.IntegerField(
        min_value=0,
        max_value=20,
        initial=3,
        required=False,
        label="Initial Rounds (when creating)",
        help_text="Automatically creates Round 1, Round 2, etc. on new events.",
    )

    class Meta:
        model = Event
        fields = ["name", "date", "status", "description"]
        widgets = {
            "name": forms.TextInput(
                attrs={"class": INPUT_CLASS, "placeholder": "e.g. Code Vortex Hackathon"}
            ),
            "date": forms.DateInput(attrs={"class": INPUT_CLASS, "type": "date"}),
            "status": forms.Select(attrs={"class": INPUT_CLASS}),
            "description": forms.Textarea(
                attrs={
                    "class": INPUT_CLASS,
                    "rows": 3,
                    "placeholder": "Optional event notes, rules, or venue details...",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["round_count"].widget.attrs.update({"class": INPUT_CLASS})
        if self.instance and self.instance.pk:
            self.fields.pop("round_count", None)


class RoundForm(forms.ModelForm):
    class Meta:
        model = Round
        fields = ["order", "name", "status"]
        widgets = {
            "order": forms.NumberInput(attrs={"class": INPUT_CLASS, "min": 1}),
            "name": forms.TextInput(
                attrs={"class": INPUT_CLASS, "placeholder": "e.g. Round 1: Idea Pitch"}
            ),
            "status": forms.Select(attrs={"class": INPUT_CLASS}),
        }


class ParticipantForm(forms.ModelForm):
    class Meta:
        model = Participant
        fields = ["name", "team", "college", "event", "status"]
        widgets = {
            "name": forms.TextInput(
                attrs={"class": INPUT_CLASS, "placeholder": "e.g. Aditya Goswami"}
            ),
            "team": forms.TextInput(
                attrs={"class": INPUT_CLASS, "placeholder": "e.g. Team Vortex"}
            ),
            "college": forms.TextInput(
                attrs={"class": INPUT_CLASS, "placeholder": "e.g. SRGI Jabalpur"}
            ),
            "event": forms.Select(attrs={"class": INPUT_CLASS}),
            "status": forms.Select(attrs={"class": INPUT_CLASS}),
        }


class AttendanceStatusForm(forms.ModelForm):
    class Meta:
        model = Participant
        fields = ["status"]
        widgets = {
            "status": forms.Select(attrs={"class": INPUT_CLASS}),
        }