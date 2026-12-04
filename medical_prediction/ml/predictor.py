import pandas as pd
from typing import Dict, Any
from .config import FEATURE_COLUMNS
from .model_loader import ModelLoader


def _prepare_input(disease_name: str, feature_dict: Dict[str, Any]) -> pd.DataFrame:
    """
    Internal helper to validate input dictionary against the exact feature columns
    used during model training, and convert it into a Pandas DataFrame.
    """
    required_cols = FEATURE_COLUMNS[disease_name]

    missing_cols = [col for col in required_cols if col not in feature_dict]
    if missing_cols:
        raise ValueError(f"Missing required features for {disease_name}: {missing_cols}")

    df = pd.DataFrame([feature_dict])
    df = df[required_cols]
    return df


def _build_binary_response(
    prediction: int,
    proba_pair,
    negative_label: str,
    positive_label: str,
    low_summary: str,
    high_summary: str,
    store_label_neg: str = "Low Risk",
    store_label_pos: str = "Elevated Risk",
) -> dict:
    is_positive = int(prediction) == 1
    confidence = float(proba_pair[1] if is_positive else proba_pair[0])
    risk_score = float(proba_pair[1])
    return {
        "prediction": int(prediction),
        "label": store_label_pos if is_positive else store_label_neg,
        "display_label": positive_label if is_positive else negative_label,
        "plain_summary": high_summary if is_positive else low_summary,
        "is_high_risk": is_positive,
        "probability": round(confidence, 4),
        "probability_percent": round(confidence * 100, 2),
        "risk_score": round(risk_score, 4),
    }


def predict_diabetes(feature_dict: Dict[str, Any]) -> dict:
    model = ModelLoader.get_model('diabetes')
    df = _prepare_input('diabetes', feature_dict)

    prediction = int(model.predict(df)[0])
    proba = model.predict_proba(df)[0]

    return _build_binary_response(
        prediction,
        proba,
        negative_label="Low Risk — No Diabetes Signs Detected",
        positive_label="Elevated Risk — Diabetes Indicators Found",
        low_summary="Your health indicators do not show a strong diabetes risk pattern. Maintain balanced nutrition, regular activity, and periodic routine checkups.",
        high_summary="Several indicators align with elevated diabetes risk. Consider booking a fasting blood sugar / HbA1c test with a healthcare provider for confirmation.",
        store_label_neg="Low Risk",
        store_label_pos="Elevated Risk",
    )


def predict_heart(feature_dict: Dict[str, Any]) -> dict:
    model = ModelLoader.get_model('heart')
    df = _prepare_input('heart', feature_dict)

    prediction = int(model.predict(df)[0])
    proba = model.predict_proba(df)[0]

    return _build_binary_response(
        prediction,
        proba,
        negative_label="Low Cardiovascular Risk",
        positive_label="Elevated Cardiovascular Risk",
        low_summary="Your inputs suggest a lower overall cardiovascular risk profile. Keep monitoring blood pressure, sleep, and heart-healthy habits.",
        high_summary="Your inputs show patterns linked to higher cardiovascular risk. Please consult a doctor for a proper cardiac evaluation (BP, ECG, lipid profile).",
        store_label_neg="Low Risk",
        store_label_pos="High Risk",
    )


def predict_kidney(feature_dict: Dict[str, Any]) -> dict:
    model = ModelLoader.get_model('kidney')
    df = _prepare_input('kidney', feature_dict)

    prediction = int(model.predict(df)[0])
    probabilities = model.predict_proba(df)[0]

    # Kidney uses LabelEncoder mapping:
    # 0: High_Risk, 1: Low_Risk, 2: Moderate_Risk, 3: No_Disease, 4: Severe_Disease
    labels_map = {
        0: ("High Risk", "High Kidney Risk Detected", True, "Key kidney markers show high-risk patterns. Please consult a physician or nephrologist promptly with your lab report."),
        1: ("Low Risk", "Low Kidney Risk", False, "Most indicators appear stable with mild variations. Stay well-hydrated and follow up during routine blood/urine checkups."),
        2: ("Moderate Risk", "Moderate Kidney Risk", True, "Some renal markers suggest moderate risk. Discuss a kidney function panel (creatinine, eGFR, urine albumin) with your doctor."),
        3: ("No Disease", "Low Risk — Normal Kidney Pattern", False, "Your kidney health indicators align with normal function. Continue healthy hydration and routine monitoring."),
        4: ("Severe Disease", "Severe Kidney Risk Indicators", True, "Critical kidney risk patterns detected. Please seek prompt medical attention and professional lab review."),
    }

    label, display_label, is_high_risk, summary = labels_map.get(
        prediction,
        ("Unknown", "Assessment Completed", False, "Please review these metrics with a qualified healthcare professional.")
    )
    confidence = float(probabilities[prediction]) if prediction < len(probabilities) else float(probabilities.max())
    # Disease risk probability = 1 - P(No_Disease)
    no_disease_prob = float(probabilities[3]) if len(probabilities) > 3 else 0.0
    risk_score = max(0.0, min(1.0, 1.0 - no_disease_prob))

    return {
        "prediction": prediction,
        "label": label,
        "display_label": display_label,
        "plain_summary": summary,
        "is_high_risk": is_high_risk,
        "probability": round(confidence, 4),
        "probability_percent": round(confidence * 100, 2),
        "risk_score": round(risk_score, 4),
    }


def predict_liver(feature_dict: Dict[str, Any]) -> dict:
    model = ModelLoader.get_model('liver')
    df = _prepare_input('liver', feature_dict)

    prediction = int(model.predict(df)[0])
    proba = model.predict_proba(df)[0]

    return _build_binary_response(
        prediction,
        proba,
        negative_label="Low Risk — Normal Liver Pattern",
        positive_label="Elevated Risk — Liver Stress Indicators",
        low_summary="Your liver panel indicators fall within a low-risk range. Continue balanced nutrition and avoid unnecessary liver stressors.",
        high_summary="Some liver enzyme or bilirubin values suggest potential liver stress. Consult a doctor to review a full Liver Function Test (LFT).",
        store_label_neg="Low Risk",
        store_label_pos="Elevated Risk",
    )


def predict_breast_cancer(feature_dict: Dict[str, Any]) -> dict:
    model = ModelLoader.get_model('breast_cancer')
    df = _prepare_input('breast_cancer', feature_dict)

    prediction = int(model.predict(df)[0])
    proba = model.predict_proba(df)[0]

    # Sklearn load_breast_cancer maps 0 to Malignant, 1 to Benign.
    is_malignant = prediction == 0
    confidence = float(proba[0] if is_malignant else proba[1])
    risk_score = float(proba[0])

    return {
        "prediction": prediction,
        "label": "Malignant" if is_malignant else "Benign",
        "display_label": "Malignant (High-Risk Cellular Pattern)" if is_malignant else "Benign (Non-Cancerous Pattern)",
        "plain_summary": (
            "Cytology measurements align with a malignant (high-risk) pattern. Immediate oncologist/pathologist review of the biopsy is essential."
            if is_malignant
            else "Cytology measurements align with a benign (non-cancerous) pattern. Always confirm biopsy findings with your pathologist or physician."
        ),
        "is_high_risk": is_malignant,
        "probability": round(confidence, 4),
        "probability_percent": round(confidence * 100, 2),
        "risk_score": round(risk_score, 4),
    }
