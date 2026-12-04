from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
import os, json, urllib.request
from django.core.cache import cache
from django.contrib.auth import views as auth_views
from functools import wraps

from .models import PredictionHistory, SymptomAnalysisHistory, DocumentAnalysisHistory, UserProfile, HealthAssistantHistory
from .utils import save_prediction_history
from .forms import (
    DiabetesForm, HeartForm, KidneyForm, LiverForm, BreastCancerForm, CustomUserCreationForm, SymptomAnalyzerForm, DocumentUploadForm, UserProfileForm, HealthAssistantForm
)
from .ml.predictor import (
    predict_diabetes, predict_heart, predict_kidney, 
    predict_liver, predict_breast_cancer
)
from .ml.symptom_analyzer import analyze_symptoms_with_llm
from .ml.document_analyzer import analyze_medical_document
from .ml.assistant import ask_health_assistant
from .ml.feature_meta import get_feature_meta
import markdown


def send_custom_email(subject, body, recipient_list, html_message=None):
    """
    Sends email via Google Apps Script Webhook (HTTPS) to bypass Render SMTP blocks.
    Falls back to Django's standard send_mail if webhook URL is not configured.
    """
    webhook_url = getattr(settings, 'GMAIL_WEBHOOK_URL', '') or os.getenv('GMAIL_WEBHOOK_URL', '')

    if webhook_url:
        data = {
            'to': recipient_list[0],
            'subject': subject,
            'htmlBody': html_message if html_message else body.replace('\n', '<br>')
        }
        req = urllib.request.Request(
            webhook_url,
            data=json.dumps(data).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
        urllib.request.urlopen(req, timeout=10)
    else:
        send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, recipient_list, fail_silently=False, html_message=html_message)

# --- Public Views ---
def landing_view(request):
    return render(request, 'pages/landing.html')

def contact_view(request):
    sent = False
    if request.method == 'POST':
        name = request.POST.get('name', 'Unknown User')
        email = request.POST.get('email', 'No Email')
        message = request.POST.get('message', 'No Message')
        
        subject = f"MediSense Contact Form: Message from {name}"
        body = f"Name: {name}\nEmail: {email}\n\nMessage:\n{message}"
        
        try:
            webhook_url = getattr(settings, 'GMAIL_WEBHOOK_URL', '') or os.getenv('GMAIL_WEBHOOK_URL', '')
            if webhook_url or (settings.EMAIL_HOST_USER and settings.EMAIL_HOST_USER != 'test@example.com'):
                send_custom_email(
                    subject,
                    body,
                    [settings.EMAIL_HOST_USER]
                )
        except Exception as e:
            import logging
            logging.warning(f"Contact email delivery skipped/failed: {e}")

        sent = True

    return render(request, 'pages/contact.html', {'sent': sent})

def privacy_view(request):
    return render(request, 'pages/privacy.html')

def terms_view(request):
    return render(request, 'pages/terms.html')

@login_required
def delete_account_view(request):
    if request.method == 'POST':
        confirm_username = request.POST.get('confirm_username')
        if confirm_username == request.user.username:
            user = request.user
            logout(request)
            user.delete()
            messages.success(request, 'Your account has been successfully deleted.')
            return redirect('landing')
        else:
            messages.error(request, 'Username confirmation did not match. Account deletion aborted.')
    return redirect('profile')

# --- Authentication Views ---
class RateLimitedPasswordResetView(auth_views.PasswordResetView):
    def post(self, request, *args, **kwargs):
        email = request.POST.get('email')
        client_ip = request.META.get('REMOTE_ADDR')
        
        if email:
            # Rate limit by email and IP
            cache_key = f'password_reset_{email}_{client_ip}'
            attempts = cache.get(cache_key, 0)
            
            if attempts >= 3:
                messages.error(request, 'Too many requests. Please wait 30 minutes before trying again.')
                return redirect('password_reset')
            
            # Increment attempts and set cache for 30 minutes
            cache.set(cache_key, attempts + 1, 60 * 30)
            
        return super().post(request, *args, **kwargs)

def gemini_rate_limit(limit=5, timeout=1800):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if request.method == 'POST':
                client_ip = request.META.get('REMOTE_ADDR')
                user_identifier = request.user.id if request.user.is_authenticated else client_ip
                cache_key = f'gemini_rate_limit_{user_identifier}'
                
                attempts = cache.get(cache_key, 0)
                if attempts >= limit:
                    messages.error(request, 'You have reached the limit for AI requests (5 per 30 mins). Please try again later.')
                    return redirect('dashboard')
                
                cache.set(cache_key, attempts + 1, timeout)
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
        
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account created successfully! Please log in to continue.')
            return redirect('login')
        else:
            messages.error(request, 'Registration failed. Please correct the errors below.')
    else:
        form = CustomUserCreationForm()
    return render(request, 'auth/register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
        
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {username}!')
                return redirect('dashboard')
        messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
    return render(request, 'auth/login.html', {'form': form})

def logout_view(request):
    if request.method == 'POST':
        logout(request)
        messages.info(request, 'You have successfully logged out.')
    return redirect('login')

@login_required
def profile_view(request):
    # Ensure profile exists
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('profile')
        else:
            for errs in form.errors.values():
                for err in errs:
                    messages.error(request, err)
    else:
        form = UserProfileForm(instance=profile)
        
    return render(request, 'auth/profile.html', {'form': form, 'profile': profile})

# --- Dashboard & History Views ---
@login_required
def dashboard_view(request):
    recent_history = PredictionHistory.objects.filter(user=request.user)[:5]
    return render(request, 'pages/dashboard.html', {'recent_history': recent_history})

@login_required
def history_view(request):
    model_filter = request.GET.get('model', '')
    if model_filter:
        history = PredictionHistory.objects.filter(user=request.user, disease=model_filter).order_by('-created_at')
    else:
        history = PredictionHistory.objects.filter(user=request.user).order_by('-created_at')
        
    return render(request, 'pages/history.html', {'history': history, 'current_filter': model_filter})

@login_required
def delete_history_item_view(request, item_id):
    if request.method == 'POST':
        item = PredictionHistory.objects.filter(id=item_id, user=request.user).first()
        if item:
            item.delete()
            messages.success(request, 'History record deleted.')
        else:
            messages.error(request, 'Record not found.')
    return redirect('history')

@login_required
def delete_all_history_view(request):
    if request.method == 'POST':
        PredictionHistory.objects.filter(user=request.user).delete()
        messages.success(request, 'All prediction history has been cleared.')
    return redirect('history')

DISEASE_AUDIENCE = {
    'diabetes': {
        'badge': 'For Everyday Users & Doctors',
        'tone': 'info',
        'text': 'Built using lifestyle, age, and basic health indicators — ideal for everyday self-screening as well as clinical triage. Leave unfamiliar fields blank to use healthy baseline defaults.'
    },
    'heart': {
        'badge': 'For Everyday Users & Doctors',
        'tone': 'info',
        'text': 'Uses general health, age, height/weight, sleep, and medical history questions suitable for everyday users and clinicians. Optional clinical fields can be skipped if unknown.'
    },
    'kidney': {
        'badge': 'Best with Lab Report / Clinician Review',
        'tone': 'warning',
        'text': 'Uses blood & urine lab parameters (Creatinine, eGFR, Blood Urea, Hemoglobin). Everyday users can enter values from a lab report or summarize their report with Document AI first.'
    },
    'liver': {
        'badge': 'Best with LFT Lab Report / Clinician Review',
        'tone': 'warning',
        'text': 'Requires Liver Function Test (LFT) numbers such as Bilirubin, SGPT/ALT, SGOT/AST, and Albumin. Best used alongside a blood lab report or by a clinician.'
    },
    'breast_cancer': {
        'badge': 'For Medical Professionals / Pathology Reports Only',
        'tone': 'danger',
        'text': 'Requires precise cytology cell-nucleus measurements from a Fine Needle Aspirate (FNA) pathology report. Everyday patients without a biopsy lab report should not rely on baseline defaults.'
    },
}


# --- Prediction Core Logic ---
def _handle_prediction(request, FormClass, predict_func, disease_name, title, description):
    result = None
    if request.method == 'POST':
        form = FormClass(request.POST)
        if form.is_valid():
            try:
                # Get clean dict of features
                feature_dict = form.cleaned_data
                
                # Apply defaults for any missing values
                for key, val in feature_dict.items():
                    if val is None or val == '':
                        meta = get_feature_meta(key)
                        feature_dict[key] = meta.get('default', 0)
                
                # Execute ML logic
                result = predict_func(feature_dict)
                
                # Save to database
                save_prediction_history(request.user, disease_name, result, feature_dict)
                
                messages.success(request, f'{title} completed successfully.')
            except Exception as e:
                messages.error(request, f'Error during prediction: {str(e)}')
    else:
        form = FormClass()
        
    context = {
        'form': form,
        'title': title,
        'description': description,
        'disease_name': disease_name,
        'audience': DISEASE_AUDIENCE.get(disease_name, {}),
        'result': result
    }
    return render(request, 'pages/prediction.html', context)

# --- Disease Specific Views ---
@login_required
def predict_diabetes_view(request):
    return _handle_prediction(
        request, DiabetesForm, predict_diabetes, 'diabetes',
        'Diabetes Risk Prediction',
        'Enter patient demographics and health indicators to predict diabetes risk using our XGBoost model.'
    )

@login_required
def predict_heart_view(request):
    return _handle_prediction(
        request, HeartForm, predict_heart, 'heart',
        'Heart Disease Prediction',
        'Analyze cardiovascular risk factors to assess the likelihood of heart disease using our robust model.'
    )

@login_required
def predict_kidney_view(request):
    return _handle_prediction(
        request, KidneyForm, predict_kidney, 'kidney',
        'Kidney Disease Prediction',
        'Predict the stage/risk of chronic kidney disease based on comprehensive lab results.'
    )

@login_required
def predict_liver_view(request):
    return _handle_prediction(
        request, LiverForm, predict_liver, 'liver',
        'Liver Disease Prediction',
        'Assess liver health parameters (Bilirubin, Albumin, etc.) to detect potential liver disease.'
    )

@login_required
def predict_breast_cancer_view(request):
    return _handle_prediction(
        request, BreastCancerForm, predict_breast_cancer, 'breast_cancer',
        'Breast Cancer Prediction',
        'Analyze cell nucleus features extracted from digitized images to predict benign or malignant status.'
    )

# --- AI Symptom Analyzer View ---
@login_required
@gemini_rate_limit(limit=5, timeout=1800)
def analyze_symptoms_view(request):
    result = None
    if request.method == 'POST':
        form = SymptomAnalyzerForm(request.POST)
        if form.is_valid():
            symptoms = form.cleaned_data.get('symptoms')
            duration = form.cleaned_data.get('duration')
            severity = form.cleaned_data.get('severity')
            additional_notes = form.cleaned_data.get('additional_notes')
            
            try:
                # Call LLM
                ai_response = analyze_symptoms_with_llm(
                    symptoms, duration, severity, additional_notes
                )
                
                # Save History
                SymptomAnalysisHistory.objects.create(
                    user=request.user,
                    symptoms=symptoms,
                    duration=duration,
                    severity=severity,
                    additional_notes=additional_notes,
                    ai_response=ai_response
                )
                
                # Render the markdown response to HTML for safe display
                result = markdown.markdown(ai_response, extensions=['extra', 'nl2br'])
                messages.success(request, 'Symptoms analyzed successfully.')
            except Exception as e:
                messages.error(request, f'Error analyzing symptoms: {str(e)}')
    else:
        form = SymptomAnalyzerForm()
        
    context = {
        'form': form,
        'title': 'AI Symptom Analyzer',
        'description': 'Describe your symptoms in detail to receive an AI-powered assessment, potential conditions, and recommended next steps.',
        'result': result
    }
    return render(request, 'pages/symptom_analyzer.html', context)

# --- AI Document Analyzer View ---
@login_required
@gemini_rate_limit(limit=5, timeout=1800)
def document_analysis_view(request):
    result = None
    analyzed_file_info = None
    if request.method == 'POST':
        form = DocumentUploadForm(request.POST, request.FILES)
        if form.is_valid():
            document_type = form.cleaned_data.get('document_type')
            uploaded_file = form.cleaned_data.get('document_file')
            
            try:
                # Read file into memory
                file_bytes = uploaded_file.read()
                mime_type = uploaded_file.content_type or 'application/octet-stream'
                file_name = uploaded_file.name
                file_size_kb = round(uploaded_file.size / 1024, 1)
                analyzed_file_info = {
                    'name': file_name,
                    'size_label': f"{round(uploaded_file.size / (1024 * 1024), 2)} MB" if uploaded_file.size >= 1024 * 1024 else f"{file_size_kb} KB"
                }
                
                # Call MediSense Smart AI
                ai_response = analyze_medical_document(
                    file_bytes=file_bytes,
                    mime_type=mime_type,
                    document_type=document_type
                )
                
                # Save History (no raw file saved!)
                DocumentAnalysisHistory.objects.create(
                    user=request.user,
                    document_type=document_type,
                    file_name=file_name,
                    ai_response=ai_response
                )
                
                # Render markdown to safe HTML
                result = markdown.markdown(ai_response, extensions=['extra', 'nl2br'])
                messages.success(request, 'Document analyzed successfully.')
            except Exception as e:
                messages.error(request, f'Error processing document: {str(e)}')
    else:
        initial_data = {}
        doc_type = request.GET.get('type')
        if doc_type in ['general_report', 'lab_report', 'prescription']:
            initial_data['document_type'] = doc_type
        form = DocumentUploadForm(initial=initial_data)
        
    # Dynamically set title and description based on selected type
    effective_doc_type = request.POST.get('document_type') if request.method == 'POST' else request.GET.get('type')
    
    title = 'Document Intelligence'
    description = 'Upload your medical report, lab results, or prescription for secure AI analysis.'
    
    if effective_doc_type == 'prescription':
        title = 'Prescription Reader'
        description = 'Upload your handwritten or printed prescription to extract medicines and dosages.'
    elif effective_doc_type == 'lab_report':
        title = 'Lab Report Analyzer'
        description = 'Upload your CBC, KFT, LFT, or other blood test reports for AI interpretation.'

    context = {
        'form': form,
        'title': title,
        'description': description,
        'result': result,
        'analyzed_file_info': analyzed_file_info,
        'is_prescription': effective_doc_type == 'prescription',
    }
    return render(request, 'pages/document_analyzer.html', context)

# --- AI Health Assistant View ---
@login_required
@gemini_rate_limit(limit=5, timeout=1800)
def health_assistant_view(request):
    result = None
    if request.method == 'POST':
        form = HealthAssistantForm(request.POST)
        if form.is_valid():
            user_query = form.cleaned_data.get('query')
            
            try:
                # Optionally fetch some recent history context for the LLM
                recent_history = PredictionHistory.objects.filter(user=request.user).order_by('-created_at')[:3]
                context_str = ""
                if recent_history.exists():
                    context_str = "User's Recent Medical Predictions:\n"
                    for h in recent_history:
                        context_str += f"- {h.disease.replace('_', ' ').title()}: {h.display_label} ({h.probability_percent:.2f}% confidence)\n"
                
                # Call MediSense Smart AI
                ai_response = ask_health_assistant(user_query, context_str)
                
                # Save History
                HealthAssistantHistory.objects.create(
                    user=request.user,
                    user_query=user_query,
                    ai_response=ai_response
                )
                
                # Render markdown to HTML
                result = markdown.markdown(ai_response, extensions=['extra', 'nl2br'])
                messages.success(request, 'Assistant responded successfully.')
            except Exception as e:
                messages.error(request, f'Error from assistant: {str(e)}')
    else:
        form = HealthAssistantForm()
        
    context = {
        'form': form,
        'title': 'AI Health Assistant',
        'description': 'Ask any health-related questions. The assistant is aware of your recent prediction results.',
        'result': result
    }
    return render(request, 'pages/assistant.html', context)

# --- AI Analytics & Health Timeline View ---
import json
from collections import defaultdict

def _extract_risk_probability(record):
    """
    Convert a PredictionHistory record into an accurate disease-risk float in [0.0, 1.0],
    handling both legacy rows and new confidence-based rows (including Benign / No Disease).
    """
    prob = float(record.probability or 0.0)
    if prob > 1.0:
        prob = prob / 100.0
    prob = max(0.0, min(1.0, prob))
    lbl = (record.label or '').strip().lower()

    safe_labels = {'negative', 'low risk', 'no disease', 'benign'}
    if lbl in safe_labels:
        return round(1.0 - prob if prob > 0.5 else prob, 4)
    if lbl == 'moderate risk':
        return round(min(0.65, max(0.35, prob * 0.65)), 4)
    return round(prob, 4)


@login_required
def analytics_dashboard_view(request):
    histories = list(PredictionHistory.objects.filter(user=request.user).order_by('created_at'))
    
    if not histories:
        messages.info(request, "Not enough prediction data to generate analytics. Please take some risk assessments first.")
        return redirect('dashboard')

    all_diseases = ['diabetes', 'heart', 'kidney', 'liver', 'breast_cancer']
    disease_labels_map = {
        'diabetes': 'Diabetes',
        'heart': 'Heart Disease',
        'kidney': 'Kidney Disease',
        'liver': 'Liver Disease',
        'breast_cancer': 'Breast Cancer',
    }

    # 1. Aggregate Risk & Trends per disease
    disease_map = defaultdict(list)
    for h in histories:
        disease_map[h.disease].append(h)
        
    latest_risks = {}
    trends = []
    
    for disease, records in disease_map.items():
        latest_record = records[-1]
        latest_risk = _extract_risk_probability(latest_record)
        latest_risks[disease] = latest_risk
        
        if len(records) > 1:
            prev_record = records[-2]
            prev_risk = _extract_risk_probability(prev_record)
            delta = latest_risk - prev_risk
            if abs(delta) >= 0.02: # Log meaningful risk shifts >= 2%
                status = "worsened" if delta > 0 else "improved"
                trends.append({
                    'disease': disease_labels_map.get(disease, disease.replace('_', ' ').title()),
                    'date': latest_record.created_at,
                    'delta': round(delta * 100, 2),
                    'status': status,
                    'message': f"{disease_labels_map.get(disease, disease.replace('_', ' ').title())} risk {status} by {abs(delta * 100):.2f}%"
                })

    trends.sort(key=lambda x: x['date'], reverse=True)
    
    # 2. Overall Health Score (100 - average risk across tested diseases)
    if latest_risks:
        avg_risk = sum(latest_risks.values()) / len(latest_risks)
        health_score = max(0, min(100, int(round(100 - (avg_risk * 100)))))
    else:
        health_score = 100
        
    # 3. Highest / Lowest Risk among tested diseases
    highest_disease = max(latest_risks, key=latest_risks.get) if latest_risks else None
    lowest_disease = min(latest_risks, key=latest_risks.get) if latest_risks else None

    # 4. Radar Chart: always include all 5 diseases so radar polygon never collapses
    radar_labels = [disease_labels_map[d] for d in all_diseases]
    radar_data = [round(latest_risks.get(d, 0.0) * 100, 2) for d in all_diseases]
    radar_tested = [d in latest_risks for d in all_diseases]

    # 5. Progression Line Chart: plot chronologically across events (or daily if >= 3 unique dates)
    unique_dates = sorted({h.created_at.strftime('%Y-%m-%d') for h in histories})
    tested_diseases = [d for d in all_diseases if d in disease_map]
    chart_datasets = {d: [] for d in tested_diseases}

    if len(unique_dates) >= 3:
        chart_labels = unique_dates
        current_state = {d: None for d in tested_diseases}
        for date_str in unique_dates:
            day_records = [h for h in histories if h.created_at.strftime('%Y-%m-%d') == date_str]
            for h in day_records:
                if h.disease in current_state:
                    current_state[h.disease] = round(_extract_risk_probability(h) * 100, 2)
            for d in tested_diseases:
                chart_datasets[d].append(current_state[d])
    else:
        # Same-day or few-days testing: plot each assessment step so user sees progression immediately
        chart_labels = []
        current_state = {d: None for d in tested_diseases}
        for idx, h in enumerate(histories, start=1):
            chart_labels.append(f"#{idx} ({h.created_at.strftime('%b %d, %H:%M')})")
            if h.disease in current_state:
                current_state[h.disease] = round(_extract_risk_probability(h) * 100, 2)
            for d in tested_diseases:
                chart_datasets[d].append(current_state[d])

    context = {
        'health_score': health_score,
        'total_predictions': len(histories),
        'tested_count': len(latest_risks),
        'highest_disease': disease_labels_map.get(highest_disease, highest_disease.replace('_', ' ').title()) if highest_disease else "None",
        'highest_risk_val': round(latest_risks.get(highest_disease, 0) * 100, 2) if highest_disease else 0.0,
        'lowest_disease': disease_labels_map.get(lowest_disease, lowest_disease.replace('_', ' ').title()) if lowest_disease else "None",
        'lowest_risk_val': round(latest_risks.get(lowest_disease, 0) * 100, 2) if lowest_disease else 0.0,
        'trends': trends[:5],
        'radar_labels': json.dumps(radar_labels),
        'radar_data': json.dumps(radar_data),
        'radar_tested': json.dumps(radar_tested),
        'line_labels': json.dumps(chart_labels),
        'line_datasets': json.dumps(chart_datasets),
    }
    return render(request, 'pages/analytics.html', context)
