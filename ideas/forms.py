from django import forms

from .models import Idea


class IdeaForm(forms.ModelForm):
    class Meta:
        model = Idea
        fields = ["title", "description"]

    def clean_title(self):
        title = self.cleaned_data["title"]
        if Idea.objects.filter(title__iexact=title).exists():
            raise forms.ValidationError(
                "This idea is already on the board. Give it your vote instead!"
            )
        return title
