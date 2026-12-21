from django import forms
from .models import Store, Product, Review, ReviewResponse


class StoreForm(forms.ModelForm):

    # No need to include 'owner' from the 'Store" model
    # because the logged-in user is automatically assigned
    # as the ownser by the view
    class Meta:
        model = Store
        fields = ["name", "description"]


class ProductForm(forms.ModelForm):

    class Meta:
        model = Product
        fields = [
            "name",
            "description",
            "price",
            "image",
            "is_active"
        ]


class ReviewForm(forms.ModelForm):

    class Meta:
        model = Review
        fields = ["rating", "comment"]

        widgets = {
            "rating": forms.NumberInput(
                attrs={
                    "min": 1,
                    "max": 5
                }
            )
        }

    def clean_rating(self):
        rating = self.cleaned_data["rating"]

        if rating < 1 or rating > 5:
            raise forms.ValidationError(
                "Rating must be between 1 and 5."
            )

        return rating


class ReviewResponseForm(forms.ModelForm):

    class Meta:
        model = ReviewResponse
        fields = ["response"]
