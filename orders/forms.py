from django import forms
from .models import Order, Stock
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column, Field


class OrderCreateForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = [
            'stock', 'order_type', 'order_side', 'quantity',
            'price', 'stop_price', 'notes'
        ]
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column('stock', css_class='form-group col-md-6 mb-3'),
                Column('order_type', css_class='form-group col-md-6 mb-3'),
            ),
            Row(
                Column('order_side', css_class='form-group col-md-4 mb-3'),
                Column('quantity', css_class='form-group col-md-4 mb-3'),
                Column('price', css_class='form-group col-md-4 mb-3'),
            ),
            Row(
                Column('stop_price', css_class='form-group col-md-6 mb-3'),
                Column(css_class='form-group col-md-6 mb-3'),
            ),
            Field('notes', css_class='mb-3'),
            Submit('submit', 'Create Order', css_class='btn btn-primary')
        )

    def clean(self):
        cleaned_data = super().clean()
        order_type = cleaned_data.get('order_type')
        price = cleaned_data.get('price')
        stop_price = cleaned_data.get('stop_price')

        if order_type in ['LIMIT', 'STOP_LOSS_LIMIT'] and not price:
            self.add_error('price', 'Price is required for limit orders')

        if order_type in ['STOP_LOSS', 'STOP_LOSS_LIMIT'] and not stop_price:
            self.add_error('stop_price', 'Stop price is required for stop loss orders')

        return cleaned_data


class OrderApprovalForm(forms.Form):
    action = forms.ChoiceField(
        choices=[('approve', 'Approve'), ('reject', 'Reject')],
        widget=forms.RadioSelect,
        required=True
    )
    rejection_reason = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3}),
        required=False,
        help_text='Required if rejecting the order'
    )

    def clean(self):
        cleaned_data = super().clean()
        action = cleaned_data.get('action')
        rejection_reason = cleaned_data.get('rejection_reason')

        if action == 'reject' and not rejection_reason:
            self.add_error('rejection_reason', 'Rejection reason is required when rejecting an order')

        return cleaned_data
