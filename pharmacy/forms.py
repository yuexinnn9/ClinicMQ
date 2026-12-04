"""Forms for medicine inventory and restocking."""

from django import forms

from .services import validate_medicine


class MedicineForm(forms.Form):
    name = forms.CharField(
        label="Name", max_length=100,
        widget=forms.TextInput(attrs={"placeholder": "e.g. Paracetamol 500mg"}),
        help_text="Include the strength, e.g. 500mg or 100ml.",
        error_messages={
            "required": "Enter the medicine name.",
            "max_length": "Medicine name must be at most 100 characters.",
        },
    )
    category = forms.CharField(
        label="Category", max_length=50,
        widget=forms.TextInput(attrs={"placeholder": "e.g. Analgesic", "list": "category-list"}),
        error_messages={
            "required": "Enter the category, e.g. Analgesic.",
            "max_length": "Category must be at most 50 characters.",
        },
    )
    unit = forms.CharField(
        label="Unit", max_length=20,
        widget=forms.TextInput(attrs={"placeholder": "e.g. tablets", "list": "unit-list"}),
        help_text="How it is counted and sold.",
        error_messages={
            "required": "Enter the unit, e.g. tablets or bottles.",
            "max_length": "Unit must be at most 20 characters.",
        },
    )
    unit_price = forms.DecimalField(
        label="Unit price (RM)", max_digits=8, decimal_places=2,
        widget=forms.NumberInput(attrs={
            "step": "0.01", "min": "0.01", "inputmode": "decimal", "placeholder": "0.50",
        }),
        error_messages={
            "required": "Enter the unit price, e.g. 0.50.",
            "invalid": "Enter a valid unit price, e.g. 0.50.",
            "max_digits": "Unit price must have at most 8 digits in total.",
            "max_decimal_places": "Unit price must have at most 2 decimal places.",
            "max_whole_digits": "Unit price must have at most 6 digits before the decimal point.",
        },
    )
    expiry_date = forms.DateField(
        label="Expiry date",
        widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        error_messages={
            "required": "Enter the expiry date.",
            "invalid": "Enter a valid expiry date.",
        },
    )
    quantity = forms.IntegerField(
        label="Quantity in stock", widget=forms.NumberInput(attrs={"min": "0"}),
        error_messages={
            "required": "Enter the quantity in stock.",
            "invalid": "Enter a whole number for the quantity in stock.",
        },
    )
    reorder_level = forms.IntegerField(
        label="Reorder level", initial=10, widget=forms.NumberInput(attrs={"min": "0"}),
        help_text="Shows Low stock at or below this number.",
        error_messages={
            "required": "Enter the reorder level.",
            "invalid": "Enter a whole number for the reorder level.",
        },
    )

    def __init__(self, *args, medicine=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.medicine = medicine
        if medicine is None:
            self.fields["quantity"].widget.attrs["min"] = "1"

    def clean(self):
        cleaned_data = super().clean()
        errors, _ = validate_medicine(cleaned_data, medicine=self.medicine)
        for field, message in errors.items():
            # Fields that failed parsing already have a more specific error.
            if field in cleaned_data:
                self.add_error(field, message)
        return cleaned_data


class RestockForm(forms.Form):
    expected_expiry = forms.DateField(widget=forms.HiddenInput())
    add_quantity = forms.IntegerField(label="Add Quantity", min_value=1,
                                      widget=forms.NumberInput(attrs={"autofocus": True}))
    new_quantity = forms.IntegerField(label="New Quantity", min_value=1,
                                      widget=forms.NumberInput(attrs={"autofocus": True}))
    expiry_date = forms.DateField(label="New Expiry Date",
                                  widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"))
    confirmed_same_expiry = forms.BooleanField(label="I verified that the incoming stock has the same expiry date.")
    confirmed_removed = forms.BooleanField(label="I confirm that I physically removed the expired stock.")

    def __init__(self, *args, expired, **kwargs):
        super().__init__(*args, **kwargs)
        if expired:
            del self.fields["add_quantity"], self.fields["confirmed_same_expiry"]
        else:
            del self.fields["new_quantity"], self.fields["expiry_date"], self.fields["confirmed_removed"]
