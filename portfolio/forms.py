from django import forms
from .models import Portfolio
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column, Field


class PortfolioCreateForm(forms.ModelForm):
    class Meta:
        model = Portfolio
        fields = ['name', 'description', 'initial_capital']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Field('name', css_class='mb-3'),
            Field('description', css_class='mb-3'),
            Field('initial_capital', css_class='mb-3'),
            Submit('submit', 'Create Portfolio', css_class='btn btn-primary')
        )
