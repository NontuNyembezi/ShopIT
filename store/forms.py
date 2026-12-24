"""Define forms for creating stores, products and review submissions."""

from django import forms
from .models import Store, Product, Review, ReviewResponse


class StoreForm(forms.ModelForm):
    """Collect and validate the information required to create a store.

    The store owner is excluded from the form because the view automatically
    assigns the authenticated user as the owner.
    """

    class Meta:
        """Specify the model and fields used by the store form."""

        model = Store
        fields = ["name", "description"]


class ProductForm(forms.ModelForm):
    """Collect and validate the information required to create a product."""

    class Meta:
        """Specify the model and fields used by the product form."""

        model = Product
        fields = [
            "name",
            "description",
            "price",
            "image",
            "is_active"
        ]


class ReviewForm(forms.ModelForm):
    """Collect and validate a customer's rating and product review."""

    class Meta:
        """Specify the model, fields and rating input used by
        the review form."""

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
        """Validate that the submitted product rating is between 1 and 5.

        Returns:
            int: The validated rating.

        Raises:
            ValidationError: If the rating is below 1 or above 5.
        """

        rating = self.cleaned_data["rating"]

        if rating < 1 or rating > 5:
            raise forms.ValidationError(
                "Rating must be between 1 and 5."
            )

        return rating


class ReviewResponseForm(forms.ModelForm):
    """Collect and validate a vendor's response to a customer review."""

    class Meta:
        """Specify the model and response field used by the response form."""

        model = ReviewResponse
        fields = ["response"]
