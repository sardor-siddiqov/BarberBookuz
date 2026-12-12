from django import forms
from .models import Review


class ReviewForm(forms.ModelForm):
    rating = forms.TypedChoiceField(
        choices=(
            ('', 'Bahoni tanlang'),
            (1, '1 — Juda yomon'),
            (2, '2 — Qoniqarsiz'),
            (3, '3 — O‘rtacha'),
            (4, '4 — Yaxshi'),
            (5, '5 — A’lo'),
        ),
        coerce=int,
        label='Baho (1-5)',
        error_messages={
            'required': 'Bahoni tanlang.',
            'invalid_choice': '1 dan 5 gacha bo‘lgan bahoni tanlang.',
        },
    )

    class Meta:
        model = Review
        fields = ('rating', 'comment')
        labels = {'comment': 'Izoh'}
        widgets = {'comment': forms.Textarea(attrs={'rows': 3})}

    def clean_rating(self):
        rating = self.cleaned_data['rating']
        if not 1 <= rating <= 5:
            raise forms.ValidationError('1 dan 5 gacha bo‘lgan bahoni tanlang.')
        return rating
