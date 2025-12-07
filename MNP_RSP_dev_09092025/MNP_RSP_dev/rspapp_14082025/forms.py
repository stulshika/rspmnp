from django import forms
from .models import rsp_bulk_prsl_sum
from django import forms
#import below two models
from .models import rsp_cat, rsp_sub_cat

class FinancialYearForm(forms.Form):
    FINANCIAL_YEAR_CHOICES = [
        ('2023-24', '2023-24'),
        ('2024-25', '2024-25'),
        ('2025-26', '2025-26'),
    ]
    
    financial_year = forms.ChoiceField(choices=FINANCIAL_YEAR_CHOICES, required=True)


from .models import rsp_bulk_item_detail, unit, rsp_type, mem_rspallocation

class BulkItemForm(forms.ModelForm):
    class Meta:
        model = rsp_bulk_item_detail
        fields = ['desc', 'quantity', 'unit', 'rs_type', 'cost', 'alloc', 'req_type', 'justification', 'file']

        widgets = {
            'desc': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'justification': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control'}),
            'cost': forms.NumberInput(attrs={'class': 'form-control'}),
            'file': forms.ClearableFileInput(attrs={'multiple': True}),
            'req_type': forms.RadioSelect(attrs={'class': 'form-control'}),
        }

    unit = forms.ModelChoiceField(
        queryset=unit.objects.all(),
        empty_label="Select Unit",
        widget=forms.Select(attrs={'class': 'form-control'}),
        required=True
    )
    rs_type = forms.ModelChoiceField(
        queryset=rsp_type.objects.all(),
        empty_label="Select RS Type",
        widget=forms.Select(attrs={'class': 'form-control'}),
        required=True
    )
    alloc = forms.ModelChoiceField(
        queryset=mem_rspallocation.objects.all(),
        empty_label="Select Allocation",
        widget=forms.Select(attrs={'class': 'form-control'}),
        required=True
    )

    def __init__(self, *args, **kwargs):
        view_mode = kwargs.pop('view_mode', False)  # Extract view_mode from kwargs
        super(BulkItemForm, self).__init__(*args, **kwargs)

        if view_mode:
            # Disable all fields if in view mode
            for field in self.fields.values():
                field.widget.attrs['disabled'] = 'disabled'

    def __init__(self, *args, **kwargs):
        # Extract view_mode from kwargs
        view_mode = kwargs.pop('view_mode', False)
        super().__init__(*args, **kwargs)

        if view_mode:
            for field_name, field in self.fields.items():
                if isinstance(field.widget, forms.RadioSelect):
                    field.widget.attrs['disabled'] = 'disabled'
                    field.widget.attrs['class'] = 'form-check-input' 




from .models import misc_rsp_bulk_item_detail, misc_unit, misc_rsp_type, misc_mem_rspallocation


###MISC

class MiscFinancialYearForm(forms.Form):
    FINANCIAL_YEAR_CHOICES = [
        ('2023-24', '2023-24'),
        ('2024-25', '2024-25'),
        ('2025-26', '2025-26'),
    ]
    
    financial_year = forms.ChoiceField(choices=FINANCIAL_YEAR_CHOICES, required=True)

from django import forms
from .models import rsp_bulk_item_detail, unit, rsp_type, mem_rspallocation

class MiscBulkItemForm(forms.ModelForm):
    class Meta:
        model = misc_rsp_bulk_item_detail
        fields = ['desc', 'quantity', 'unit', 'rs_type', 'cost', 'alloc', 'req_type', 'justification', 'file']

        widgets = {
            'desc': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'justification': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control'}),
            'cost': forms.NumberInput(attrs={'class': 'form-control'}),
            'file': forms.ClearableFileInput(attrs={'multiple': True}),
            'req_type': forms.RadioSelect(attrs={'class': 'form-control'}),
        }

    unit = forms.ModelChoiceField(
        queryset=misc_unit.objects.all(),
        empty_label="Select Unit",
        widget=forms.Select(attrs={'class': 'form-control'}),
        required=True
    )
    
    # Updated rs_type to fetch 'cat_desc' from rsp_cat table
    rs_type = forms.ModelChoiceField(
        queryset=rsp_cat.objects.all(),  # Fetch from rsp_cat table
        empty_label="Select RS Type",
        widget=forms.Select(attrs={'class': 'form-control', 'id': 'id_rs_type'}),
        required=True
    )
    
    alloc = forms.ModelChoiceField(
        queryset=misc_mem_rspallocation.objects.all(),
        empty_label="Select Allocation",
        widget=forms.Select(attrs={'class': 'form-control'}),
        required=True
    )

    cat_name = forms.ChoiceField(
        label="RSP Category",
        required=True,
        choices=[('', 'Select RSP Category')],
        widget=forms.Select(attrs={'class': 'form-control', 'id': 'id_cat_name'})
    )

    def __init__(self, *args, **kwargs):
        view_mode = kwargs.pop('view_mode', False)
        super(MiscBulkItemForm, self).__init__(*args, **kwargs)

        # Set initial choices for the dynamic category field based on the initial rs_type
        if 'rs_type' in self.data:
            rs_type_id = self.data.get('rs_type')
            self.fields['cat_name'].choices = self.get_categories_for_rs_type(rs_type_id)
        elif self.instance.pk:  # Prepopulate category for an existing instance
            rs_type_id = self.instance.rs_type_id
            self.fields['cat_name'].choices = self.get_categories_for_rs_type(rs_type_id)

            if self.instance.category_id:
                self.fields['cat_name'].initial = self.instance.category.sub_cat_code
        else:
            self.fields['cat_name'].choices = [('', 'Select RSP Category')]

        # Set view-only mode
        if view_mode:
            for field_name, field in self.fields.items():
                field.widget.attrs['disabled'] = 'disabled'

    def save(self, commit=True):
        instance = super(MiscBulkItemForm, self).save(commit=False)

        # Get the selected category code from the form data
        cat_code = self.cleaned_data.get('cat_name')

        # If a category is selected, retrieve the corresponding rsp_sub_cat object
        if cat_code:
            instance.category = rsp_sub_cat.objects.get(sub_cat_code=cat_code)
        else:
            instance.category = None  # Handle case where no category is selected

        if commit:
            instance.save()

        return instance


    def get_categories_for_rs_type(self, rs_type_id):
        if rs_type_id:
            return [(cat.sub_cat_code, cat.desc) for cat in rsp_sub_cat.objects.filter(cat_code_id=rs_type_id)]
        return [('', 'Select RSP Category')]
    
    