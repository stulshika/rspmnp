from django import forms
from .models import PurchaseOrder, Content

class PurchaseOrderForm(forms.ModelForm):
    class Meta:
        model = PurchaseOrder
        fields = '__all__'
        widgets = {
            # TextFields rendered as textarea with 2 rows
            # 'mav_rly': forms.Select(attrs={'class': 'form-select'}),
            'mav_prchordrnum': forms.TextInput(attrs={'class': 'form-control','maxlength': 15,'placeholder': 'Enter PO Number'}),
            'mav_prchordrsr': forms.TextInput(attrs={'class': 'form-control','maxlength': 3,'placeholder': 'Enter Serial number'}),
            'mav_rly': forms.TextInput(attrs={'class': 'form-control','maxlength': 2,'placeholder': 'Enter Railway'}),
            'mav_prchkey': forms.TextInput(attrs={'class': 'form-control','maxlength': 10,'placeholder': 'Enter PRCH Key'}),
            'mat_prchordrdate': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'mav_prchctgy': forms.TextInput(attrs={'class': 'form-control','maxlength': 10,'placeholder': 'PRCH Category'}),
            'mav_vcode': forms.TextInput(attrs={'class': 'form-control','maxlength': 8,'placeholder': 'Enter VCODE'}),
            'maf_vlue': forms.NumberInput(attrs={'class': 'form-control'}),
            'mav_crnc': forms.TextInput(attrs={'class': 'form-control','maxlength': 4, 'placeholder': 'Enter CRNC'}),
            'mav_cnse': forms.TextInput(attrs={'class': 'form-control','maxlength': 8, 'placeholder': 'Enter CNSE'}),
            'mav_cnsename': forms.Textarea(attrs={'rows': 2, 'class': 'form-control', 'maxlength': 550,'data-maxlength':550,'placeholder': 'Enter CNSE Name'}),
            'mav_firm': forms.Textarea(attrs={'rows': 2, 'class': 'form-control', 'maxlength': 150,'data-maxlength':150,'placeholder': 'Enter Firm Name'}),
            'maf_qtycancelled': forms.NumberInput(attrs={'class': 'form-control','placeholder': 'Enter Qty Cancelled'}),
            'maf_prchordrqty': forms.NumberInput(attrs={'class': 'form-control','placeholder': 'Enter PO Qty'}),
            'mav_plnum': forms.TextInput(attrs={'class': 'form-control','maxlength': 15, 'placeholder': 'Enter Part Number'}),
            'mav_desc': forms.Textarea(attrs={'rows': 2, 'class': 'form-control', 'maxlength': 4000,'data-maxlength':4000,'placeholder': 'Enter Description'}),
            'mav_unit': forms.TextInput(attrs={'class': 'form-control','maxlength': 15, 'placeholder': 'Enter Qty Supplied'}),
            'maf_qtysupplied': forms.NumberInput(attrs={'class': 'form-control','placeholder': 'Enter '}),
            'maf_blncqty': forms.NumberInput(attrs={'class': 'form-control','placeholder': 'Enter '}),
            'mat_orginaldlvrperd': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'maf_qtyrcptnote': forms.NumberInput(attrs={'class': 'form-control','placeholder': 'Enter Qty RCPT Note'}),
            'maf_rate': forms.NumberInput(attrs={'class': 'form-control','placeholder': 'Enter Rate'}),
            'maf_itemvlue': forms.NumberInput(attrs={'class': 'form-control','placeholder': 'Enter Item Value'}),
            'maf_extensionperd': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'mav_inspagnc': forms.Textarea(attrs={'rows': 2,'class': 'form-control','maxlength': 100,'data-maxlength':100, 'placeholder': 'Enter INSPAGNC'}),
            'added_by': forms.TextInput(attrs={'class': 'form-control', 'readonly': 'readonly'}),
            'attachment': forms.ClearableFileInput(attrs={'class': 'form-control'}),



        }
        help_texts = {
            'attachment': 'Only PDF files, max 20MB.',
        }

    def clean(self):
        cleaned_data = super().clean()
        num = cleaned_data.get('mav_prchordrnum')
        sr = cleaned_data.get('mav_prchordrsr')
        if PurchaseOrder.objects.filter(mav_prchordrnum=num, mav_prchordrsr=sr).exists():
            raise forms.ValidationError("A record with this MAV_PRCHORDRNUM and MAV_PRCHORDRSR already exists.")
        return cleaned_data

    def clean_mav_desc(self):
        value = self.cleaned_data.get('mav_desc', '')
        if len(value) > 500:
            raise forms.ValidationError("Description must not exceed 500 characters.")
        return value
    


class PurchaseOrderSearchForm(forms.Form):
    mav_prchordrnum = forms.CharField(required=False, label="Purchase Order Number")
    mav_plnum = forms.CharField(required=False, label="PL Number")
    mat_prchordrdate_start = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}), label="Start Date")
    mat_prchordrdate_end = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}), label="End Date")



class ContentForm(forms.ModelForm):
    class Meta:
        model = Content
        fields = ['title', 'content_type', 'file']


