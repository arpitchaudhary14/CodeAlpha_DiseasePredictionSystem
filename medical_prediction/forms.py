import os
from django import forms
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import UserProfile
from .ml.config import FEATURE_COLUMNS
from .ml.feature_meta import get_feature_meta

MAX_DOC_UPLOAD_SIZE = 5 * 1024 * 1024  # 5 MB
MAX_AVATAR_SIZE = 2 * 1024 * 1024      # 2 MB

PRIORITY_FIELDS = {
    'diabetes': ['Age', 'Sex', 'BMI', 'HighBP', 'HighChol', 'GenHlth'],
    'heart': ['AgeCategory', 'Sex', 'GeneralHealth', 'HeightInMeters', 'WeightInKilograms', 'SleepHours'],
    'kidney': ['Age of the patient', 'Blood pressure (mm/Hg)', 'Serum creatinine (mg/dl)', 'Estimated Glomerular Filtration Rate (eGFR)', 'Hemoglobin level (gms)', 'Random blood glucose level (mg/dl)'],
}

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['avatar']
        widgets = {
            'avatar': forms.FileInput(attrs={'class': 'form-control', 'accept': '.png,.jpg,.jpeg,.webp'})
        }

    def clean_avatar(self):
        avatar = self.cleaned_data.get('avatar')
        if avatar and hasattr(avatar, 'size'):
            if avatar.size > MAX_AVATAR_SIZE:
                raise ValidationError("Avatar image size cannot exceed 2 MB.")
            ext = os.path.splitext(avatar.name)[1].lower()
            if ext not in {'.png', '.jpg', '.jpeg', '.webp'}:
                raise ValidationError("Only PNG, JPG, JPEG, or WEBP images are allowed.")
        return avatar

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True, help_text="Required for account recovery and verification.")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = UserCreationForm.Meta.fields + ('email',)

def create_disease_form(disease_name):
    """
    Factory function to dynamically generate a Django form based on the 
    feature columns expected by the ML model.
    """
    if disease_name not in FEATURE_COLUMNS:
        raise ValueError(f"Unknown disease: {disease_name}")
        
    features = list(FEATURE_COLUMNS[disease_name])
    priority = [f for f in PRIORITY_FIELDS.get(disease_name, []) if f in features]
    ordered_features = priority + [f for f in features if f not in priority]

    # Create a dictionary of form fields
    fields = {}
    for feature in ordered_features:
        meta = get_feature_meta(feature)
        label = meta.get('label', feature)
        choices = meta.get('choices')
        default_val = meta.get('default')
        help_text = meta.get('help', '')
        if not help_text and ('min' in meta or 'max' in meta):
            min_v = meta.get('min', '0')
            max_v = meta.get('max', '—')
            help_text = f"Valid range: {min_v} – {max_v}"

        if choices:
            fields[feature] = forms.ChoiceField(
                label=label,
                choices=choices,
                required=False,
                initial=default_val,
                help_text=help_text,
                widget=forms.Select(attrs={'class': 'form-control'})
            )
        else:
            attrs = {
                'class': 'form-control',
                'placeholder': f"e.g. {default_val}" if default_val is not None else '',
            }
            if 'min' in meta:
                attrs['min'] = meta['min']
            if 'max' in meta:
                attrs['max'] = meta['max']

            if isinstance(default_val, float):
                attrs['step'] = 'any'
                fields[feature] = forms.FloatField(
                    label=label,
                    required=False,
                    min_value=meta.get('min'),
                    max_value=meta.get('max'),
                    help_text=help_text,
                    widget=forms.NumberInput(attrs=attrs)
                )
            elif isinstance(default_val, int):
                fields[feature] = forms.IntegerField(
                    label=label,
                    required=False,
                    min_value=meta.get('min'),
                    max_value=meta.get('max'),
                    help_text=help_text,
                    widget=forms.NumberInput(attrs=attrs)
                )
            else:
                fields[feature] = forms.CharField(
                    label=label,
                    required=False,
                    help_text=help_text,
                    widget=forms.TextInput(attrs=attrs)
                )
            
    # Dynamically create the Form class
    FormClass = type(f'{disease_name.title()}Form', (forms.Form,), fields)
    return FormClass

# Pre-generate the form classes for import in views
DiabetesForm = create_disease_form('diabetes')
HeartForm = create_disease_form('heart')
KidneyForm = create_disease_form('kidney')
LiverForm = create_disease_form('liver')
BreastCancerForm = create_disease_form('breast_cancer')

class SymptomAnalyzerForm(forms.Form):
    SEVERITY_CHOICES = [
        ('Low', 'Low - Mild discomfort, does not interfere with daily activities'),
        ('Medium', 'Medium - Bothersome, partially interferes with daily activities'),
        ('High', 'High - Severe, significantly limits daily activities'),
        ('Severe', 'Severe - Intolerable, requires immediate attention'),
    ]

    symptoms = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'E.g., Fever, headache, body pain, nausea...'
        }),
        label="Describe your symptoms in detail"
    )
    duration = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'E.g., 3 days, 2 weeks'
        }),
        label="How long have you had these symptoms?"
    )
    severity = forms.ChoiceField(
        choices=SEVERITY_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Severity of symptoms"
    )
    additional_notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Any other relevant information (e.g., existing medical conditions, medications)?'
        }),
        label="Additional Notes (Optional)"
    )

class DocumentUploadForm(forms.Form):
    DOCUMENT_TYPES = [
        ('general_report', 'General Medical Report (PDF, TXT, Image)'),
        ('lab_report', 'Lab Report / Blood Test (CBC, KFT, LFT, etc.)'),
        ('prescription', 'Prescription Reader (Image or PDF)'),
    ]

    document_type = forms.ChoiceField(
        choices=DOCUMENT_TYPES,
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Select Document Type"
    )
    document_file = forms.FileField(
        widget=forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.txt,.png,.jpg,.jpeg'}),
        label="Upload Document",
        help_text="Supported formats: PDF, TXT, PNG, JPG, JPEG • Max file size: 5 MB"
    )

    def clean_document_file(self):
        uploaded = self.cleaned_data.get('document_file')
        if uploaded:
            if uploaded.size > MAX_DOC_UPLOAD_SIZE:
                raise ValidationError("File is too large. Maximum allowed size is 5 MB.")
            ext = os.path.splitext(uploaded.name)[1].lower()
            if ext not in {'.pdf', '.txt', '.png', '.jpg', '.jpeg'}:
                raise ValidationError("Unsupported file type. Please upload PDF, TXT, PNG, JPG, or JPEG.")
        return uploaded

class HealthAssistantForm(forms.Form):
    query = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'E.g., What does my high fasting glucose mean? Or, how can I improve my sleep?'
        }),
        label="Ask a health question"
    )
