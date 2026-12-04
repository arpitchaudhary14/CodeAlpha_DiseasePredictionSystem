# medical_prediction/ml/feature_meta.py

# Mapping for all features to human-readable labels, defaults, ranges, helpful descriptions, and choices.
# Format: 'RawFeatureName': {'label': ..., 'default': ..., 'min': ..., 'max': ..., 'help': ..., 'choices': ...}

FEATURE_META = {
    # --- Diabetes Features ---
    'HighBP': {'label': 'High Blood Pressure', 'default': 0, 'choices': [(0, 'No'), (1, 'Yes')], 'help': 'Have you ever been told by a doctor that you have high BP (hypertension)?'},
    'HighChol': {'label': 'High Cholesterol', 'default': 0, 'choices': [(0, 'No'), (1, 'Yes')], 'help': 'Have you ever been told your blood cholesterol is high?'},
    'CholCheck': {'label': 'Cholesterol Check in 5 Years', 'default': 1, 'choices': [(0, 'No'), (1, 'Yes')], 'help': 'Have you had a cholesterol blood test in the last 5 years?'},
    'BMI': {'label': 'Body Mass Index (BMI)', 'default': 25.0, 'min': 10.0, 'max': 99.0, 'help': 'Healthy range: 18.5 – 24.9 | Valid: 10 – 99 (Weight kg / Height m²)'},
    'Smoker': {'label': 'Smoked 100+ Cigarettes in Lifetime', 'default': 0, 'choices': [(0, 'No'), (1, 'Yes')], 'help': 'Roughly 5 packs or more across your entire lifetime.'},
    'Stroke': {'label': 'History of Stroke', 'default': 0, 'choices': [(0, 'No'), (1, 'Yes')], 'help': 'Have you ever had a stroke?'},
    'HeartDiseaseorAttack': {'label': 'Coronary Heart Disease or Heart Attack', 'default': 0, 'choices': [(0, 'No'), (1, 'Yes')], 'help': 'History of heart attack (MI) or coronary heart disease.'},
    'PhysActivity': {'label': 'Physical Activity (Past 30 Days)', 'default': 1, 'choices': [(0, 'No'), (1, 'Yes')], 'help': 'Any exercise/walking/sports outside your regular job in the last 30 days.'},
    'Fruits': {'label': 'Eat Fruit 1+ Time Daily', 'default': 1, 'choices': [(0, 'No'), (1, 'Yes')], 'help': 'Do you eat fruit at least once per day?'},
    'Veggies': {'label': 'Eat Vegetables 1+ Time Daily', 'default': 1, 'choices': [(0, 'No'), (1, 'Yes')], 'help': 'Do you eat vegetables at least once per day?'},
    'HvyAlcoholConsump': {'label': 'Heavy Alcohol Consumption', 'default': 0, 'choices': [(0, 'No'), (1, 'Yes')], 'help': 'Men: >14 drinks/week, Women: >7 drinks/week.'},
    'AnyHealthcare': {'label': 'Have Healthcare / Insurance Coverage', 'default': 1, 'choices': [(0, 'No'), (1, 'Yes')], 'help': 'Any health insurance or regular medical care coverage.'},
    'NoDocbcCost': {'label': 'Skipped Doctor Due to Cost', 'default': 0, 'choices': [(0, 'No'), (1, 'Yes')], 'help': 'Needed to see a doctor in the past 12 months but could not due to cost.'},
    'GenHlth': {'label': 'Overall General Health', 'default': 3, 'choices': [(1, '1 - Excellent'), (2, '2 - Very Good'), (3, '3 - Good'), (4, '4 - Fair'), (5, '5 - Poor')], 'help': 'How would you rate your general health today (1 = best, 5 = poor)?'},
    'MentHlth': {'label': 'Poor Mental Health Days (0–30)', 'default': 0, 'min': 0, 'max': 30, 'help': 'Range: 0 – 30 days in past month with stress, anxiety, or low mood.'},
    'PhysHlth': {'label': 'Poor Physical Health Days (0–30)', 'default': 0, 'min': 0, 'max': 30, 'help': 'Range: 0 – 30 days in past month with physical illness or injury.'},
    'DiffWalk': {'label': 'Difficulty Walking or Climbing Stairs', 'default': 0, 'choices': [(0, 'No'), (1, 'Yes')], 'help': 'Serious difficulty walking or climbing stairs.'},
    'Sex': {'label': 'Biological Sex', 'default': 0, 'choices': [(0, 'Female'), (1, 'Male')], 'help': 'Biological sex used in clinical risk baselines.'},
    'Age': {'label': 'Age Group (1–13)', 'default': 7, 'choices': [(1, '18–24'), (2, '25–29'), (3, '30–34'), (4, '35–39'), (5, '40–44'), (6, '45–49'), (7, '50–54'), (8, '55–59'), (9, '60–64'), (10, '65–69'), (11, '70–74'), (12, '75–79'), (13, '80+')], 'help': 'Select your age bracket.'},
    'Education': {'label': 'Education Level', 'default': 4, 'choices': [(1, '1 - Never attended'), (2, '2 - Elementary'), (3, '3 - Some high school'), (4, '4 - High school graduate'), (5, '5 - Some college'), (6, '6 - College graduate')], 'help': 'Highest completed education level (optional demographic factor).'},
    'Income': {'label': 'Annual Household Income Tier', 'default': 5, 'choices': [(1, '1 - <$10k'), (2, '2 - $10k–$15k'), (3, '3 - $15k–$20k'), (4, '4 - $20k–$25k'), (5, '5 - $25k–$35k'), (6, '6 - $35k–$50k'), (7, '7 - $50k–$75k'), (8, '8 - $75k+')], 'help': 'Optional socioeconomic bracket from the survey dataset.'},

    # --- Heart Features ---
    'State': {'label': 'Region / US State', 'default': 'California', 'help': 'Dataset region field — leave default if outside the US.'},
    'GeneralHealth': {'label': 'Overall General Health', 'default': 'Good', 'choices': [('Excellent', 'Excellent'), ('Very good', 'Very Good'), ('Good', 'Good'), ('Fair', 'Fair'), ('Poor', 'Poor')], 'help': 'How would you rate your overall health?'},
    'PhysicalHealthDays': {'label': 'Poor Physical Health Days (0–30)', 'default': 0, 'min': 0, 'max': 30, 'help': 'Range: 0 – 30 days of physical illness/injury in the last 30 days.'},
    'MentalHealthDays': {'label': 'Poor Mental Health Days (0–30)', 'default': 0, 'min': 0, 'max': 30, 'help': 'Range: 0 – 30 days of stress or poor mental health in the last 30 days.'},
    'LastCheckupTime': {'label': 'Last Routine Doctor Checkup', 'default': 'Within past year', 'choices': [('Within past year', 'Within past year'), ('Within past 2 years', 'Within past 2 years'), ('Within past 5 years', 'Within past 5 years'), ('5 or more years ago', '5 or more years ago')], 'help': 'When did you last visit a doctor for a routine checkup?'},
    'PhysicalActivities': {'label': 'Regular Physical Activity', 'default': 'Yes', 'choices': [('No', 'No'), ('Yes', 'Yes')], 'help': 'Exercise or physical activity during the past 30 days.'},
    'SleepHours': {'label': 'Average Sleep Hours / Night', 'default': 7.0, 'min': 1.0, 'max': 24.0, 'help': 'Healthy range: 7 – 9 hours/night (Valid: 1 – 24 hrs).'},
    'RemovedTeeth': {'label': 'Permanent Teeth Removed', 'default': 'None of them', 'choices': [('None of them', 'None of them'), ('1 to 5', '1 to 5'), ('6 or more, but not all', '6 or more, not all'), ('All', 'All')], 'help': 'Teeth removed due to decay or gum disease (correlated with cardiac risk).'},
    'HadAngina': {'label': 'History of Angina / Chest Pain', 'default': 'No', 'choices': [('No', 'No'), ('Yes', 'Yes')], 'help': 'Ever diagnosed with angina or coronary heart disease?'},
    'HadStroke': {'label': 'History of Stroke', 'default': 'No', 'choices': [('No', 'No'), ('Yes', 'Yes')]},
    'HadAsthma': {'label': 'History of Asthma', 'default': 'No', 'choices': [('No', 'No'), ('Yes', 'Yes')]},
    'HadSkinCancer': {'label': 'History of Skin Cancer', 'default': 'No', 'choices': [('No', 'No'), ('Yes', 'Yes')]},
    'HadCOPD': {'label': 'History of COPD / Chronic Lung Disease', 'default': 'No', 'choices': [('No', 'No'), ('Yes', 'Yes')]},
    'HadDepressiveDisorder': {'label': 'History of Depressive Disorder', 'default': 'No', 'choices': [('No', 'No'), ('Yes', 'Yes')]},
    'HadKidneyDisease': {'label': 'History of Kidney Disease', 'default': 'No', 'choices': [('No', 'No'), ('Yes', 'Yes')]},
    'HadArthritis': {'label': 'History of Arthritis', 'default': 'No', 'choices': [('No', 'No'), ('Yes', 'Yes')]},
    'HadDiabetes': {'label': 'History of Diabetes', 'default': 'No', 'choices': [('No', 'No'), ('Yes', 'Yes'), ('No, pre-diabetes or borderline diabetes', 'Pre-diabetes')]},
    'DeafOrHardOfHearing': {'label': 'Deaf or Hard of Hearing', 'default': 'No', 'choices': [('No', 'No'), ('Yes', 'Yes')]},
    'BlindOrVisionDifficulty': {'label': 'Serious Vision Difficulty', 'default': 'No', 'choices': [('No', 'No'), ('Yes', 'Yes')]},
    'DifficultyConcentrating': {'label': 'Difficulty Concentrating', 'default': 'No', 'choices': [('No', 'No'), ('Yes', 'Yes')]},
    'DifficultyWalking': {'label': 'Difficulty Walking / Stairs', 'default': 'No', 'choices': [('No', 'No'), ('Yes', 'Yes')]},
    'DifficultyDressingBathing': {'label': 'Difficulty Dressing or Bathing', 'default': 'No', 'choices': [('No', 'No'), ('Yes', 'Yes')]},
    'DifficultyErrands': {'label': 'Difficulty Doing Errands Alone', 'default': 'No', 'choices': [('No', 'No'), ('Yes', 'Yes')]},
    'SmokerStatus': {'label': 'Smoking Status', 'default': 'Never smoked', 'choices': [('Never smoked', 'Never smoked'), ('Former smoker', 'Former smoker'), ('Current smoker - now smokes some days', 'Smokes some days'), ('Current smoker - now smokes every day', 'Smokes every day')]},
    'ECigaretteUsage': {'label': 'E-Cigarette / Vaping Usage', 'default': 'Never used e-cigarettes in my entire life', 'choices': [('Never used e-cigarettes in my entire life', 'Never used'), ('Not at all (right now)', 'Not currently'), ('Use them some days', 'Some days'), ('Use them every day', 'Every day')]},
    'ChestScan': {'label': 'Had Chest Scan (CT / MRI)', 'default': 'No', 'choices': [('No', 'No'), ('Yes', 'Yes')]},
    'RaceEthnicityCategory': {'label': 'Race / Ethnicity', 'default': 'White only, Non-Hispanic', 'choices': [('White only, Non-Hispanic', 'White'), ('Black only, Non-Hispanic', 'Black'), ('Hispanic', 'Hispanic'), ('Other race only, Non-Hispanic', 'Other')]},
    'AgeCategory': {'label': 'Age Group', 'default': 'Age 40 to 44', 'choices': [('Age 18 to 24', '18 to 24'), ('Age 25 to 29', '25 to 29'), ('Age 30 to 34', '30 to 34'), ('Age 35 to 39', '35 to 39'), ('Age 40 to 44', '40 to 44'), ('Age 45 to 49', '45 to 49'), ('Age 50 to 54', '50 to 54'), ('Age 55 to 59', '55 to 59'), ('Age 60 to 64', '60 to 64'), ('Age 65 to 69', '65 to 69'), ('Age 70 to 74', '70 to 74'), ('Age 75 to 79', '75 to 79'), ('Age 80 or older', '80 or older')], 'help': 'Select your age range.'},
    'HeightInMeters': {'label': 'Height (Meters)', 'default': 1.70, 'min': 0.5, 'max': 2.6, 'help': 'Range: 0.50 – 2.60 m (Example: 1.70 m ≈ 5 ft 7 in)'},
    'WeightInKilograms': {'label': 'Weight (Kilograms)', 'default': 70.0, 'min': 20.0, 'max': 300.0, 'help': 'Range: 20 – 300 kg'},
    'AlcoholDrinkers': {'label': 'Alcohol Drinker', 'default': 'No', 'choices': [('No', 'No'), ('Yes', 'Yes')]},
    'HIVTesting': {'label': 'Ever Tested for HIV', 'default': 'No', 'choices': [('No', 'No'), ('Yes', 'Yes')]},
    'FluVaxLast12': {'label': 'Flu Vaccine (Past 12 Months)', 'default': 'No', 'choices': [('No', 'No'), ('Yes', 'Yes')]},
    'PneumoVaxEver': {'label': 'Pneumonia Vaccine Ever', 'default': 'No', 'choices': [('No', 'No'), ('Yes', 'Yes')]},
    'TetanusLast10Tdap': {'label': 'Tetanus Shot (Past 10 Years)', 'default': 'No, did not receive any tetanus shot in the past 10 years', 'choices': [('No, did not receive any tetanus shot in the past 10 years', 'No'), ('Yes, received tetanus shot but not sure what type', 'Yes, unsure type'), ('Yes, received Tdap', 'Yes, Tdap')]},
    'HighRiskLastYear': {'label': 'High-Risk Exposure (Last Year)', 'default': 'No', 'choices': [('No', 'No'), ('Yes', 'Yes')]},
    'CovidPos': {'label': 'Ever Tested Positive for COVID-19', 'default': 'No', 'choices': [('No', 'No'), ('Yes', 'Yes')]},

    # --- Liver Features ---
    'Age of the patient': {'label': 'Age (Years)', 'default': 45, 'min': 1, 'max': 120, 'help': 'Range: 1 – 120 years'},
    'Gender of the patient': {'label': 'Biological Sex', 'default': 1, 'choices': [(1, 'Male'), (0, 'Female')]},
    'Total Bilirubin': {'label': 'Total Bilirubin (mg/dL)', 'default': 1.0, 'min': 0.1, 'max': 50.0, 'help': 'Normal: 0.1 – 1.2 mg/dL (Valid: 0.1 – 50) | Pigment processed by liver'},
    'Direct Bilirubin': {'label': 'Direct Bilirubin (mg/dL)', 'default': 0.3, 'min': 0.1, 'max': 30.0, 'help': 'Normal: 0.0 – 0.3 mg/dL (Valid: 0.1 – 30) | Conjugated bilirubin'},
    'Alkphos Alkaline Phosphotase': {'label': 'Alkaline Phosphatase / ALP (IU/L)', 'default': 100.0, 'min': 10.0, 'max': 2500.0, 'help': 'Normal: 44 – 147 IU/L (Valid: 10 – 2500) | Liver & bile duct enzyme'},
    'Sgpt Alamine Aminotransferase': {'label': 'SGPT / ALT (IU/L)', 'default': 30.0, 'min': 5.0, 'max': 2500.0, 'help': 'Normal: 7 – 56 IU/L (Valid: 5 – 2500) | Key liver injury enzyme'},
    'Sgot Aspartate Aminotransferase': {'label': 'SGOT / AST (IU/L)', 'default': 30.0, 'min': 5.0, 'max': 2500.0, 'help': 'Normal: 10 – 40 IU/L (Valid: 5 – 2500) | Liver & tissue enzyme'},
    'Total Protiens': {'label': 'Total Proteins (g/dL)', 'default': 6.5, 'min': 2.0, 'max': 12.0, 'help': 'Normal: 6.0 – 8.3 g/dL (Valid: 2 – 12)'},
    'ALB Albumin': {'label': 'Albumin (g/dL)', 'default': 3.5, 'min': 1.0, 'max': 7.0, 'help': 'Normal: 3.5 – 5.0 g/dL (Valid: 1 – 7) | Primary protein made by liver'},
    'A/G Ratio Albumin and Globulin Ratio': {'label': 'A/G Ratio', 'default': 1.0, 'min': 0.1, 'max': 5.0, 'help': 'Normal: 1.1 – 2.5 (Valid: 0.1 – 5.0) | Albumin to Globulin ratio'},

    # --- Kidney Features ---
    'Blood pressure (mm/Hg)': {'label': 'Blood Pressure (mm/Hg)', 'default': 120.0, 'min': 50.0, 'max': 250.0, 'help': 'Normal systolic BP: 90 – 120 mm/Hg (Valid: 50 – 250)'},
    'Specific gravity of urine': {'label': 'Urine Specific Gravity', 'default': 1.015, 'choices': [(1.005, '1.005'), (1.010, '1.010'), (1.015, '1.015'), (1.020, '1.020'), (1.025, '1.025')], 'help': 'Normal range: 1.005 – 1.025 (Measures urine concentration)'},
    'Albumin in urine': {'label': 'Albumin in Urine (0–5)', 'default': 0, 'choices': [(i, str(i)) for i in range(6)], 'help': 'Normal: 0 (Higher numbers indicate protein leakage in urine)'},
    'Sugar in urine': {'label': 'Sugar in Urine (0–5)', 'default': 0, 'choices': [(i, str(i)) for i in range(6)], 'help': 'Normal: 0'},
    'Red blood cells in urine': {'label': 'Red Blood Cells in Urine', 'default': 'normal', 'choices': [('normal', 'Normal'), ('abnormal', 'Abnormal')]},
    'Pus cells in urine': {'label': 'Pus Cells in Urine', 'default': 'normal', 'choices': [('normal', 'Normal'), ('abnormal', 'Abnormal')]},
    'Pus cell clumps in urine': {'label': 'Pus Cell Clumps in Urine', 'default': 'notpresent', 'choices': [('notpresent', 'Not Present'), ('present', 'Present')]},
    'Bacteria in urine': {'label': 'Bacteria in Urine', 'default': 'notpresent', 'choices': [('notpresent', 'Not Present'), ('present', 'Present')]},
    'Random blood glucose level (mg/dl)': {'label': 'Random Blood Glucose (mg/dL)', 'default': 100.0, 'min': 20.0, 'max': 800.0, 'help': 'Normal random sugar: 70 – 140 mg/dL (Valid: 20 – 800)'},
    'Blood urea (mg/dl)': {'label': 'Blood Urea (mg/dL)', 'default': 30.0, 'min': 2.0, 'max': 400.0, 'help': 'Normal: 10 – 40 mg/dL (Valid: 2 – 400)'},
    'Serum creatinine (mg/dl)': {'label': 'Serum Creatinine (mg/dL)', 'default': 1.0, 'min': 0.1, 'max': 30.0, 'help': 'Normal: 0.6 – 1.3 mg/dL (Valid: 0.1 – 30) | Key kidney marker'},
    'Sodium level (mEq/L)': {'label': 'Sodium Level (mEq/L)', 'default': 140.0, 'min': 100.0, 'max': 170.0, 'help': 'Normal: 135 – 145 mEq/L (Valid: 100 – 170)'},
    'Potassium level (mEq/L)': {'label': 'Potassium Level (mEq/L)', 'default': 4.5, 'min': 2.0, 'max': 8.0, 'help': 'Normal: 3.5 – 5.1 mEq/L (Valid: 2 – 8)'},
    'Hemoglobin level (gms)': {'label': 'Hemoglobin (g/dL)', 'default': 14.0, 'min': 3.0, 'max': 22.0, 'help': 'Normal: 12.0 – 17.0 g/dL (Valid: 3 – 22)'},
    'Packed cell volume (%)': {'label': 'Packed Cell Volume (PCV %)', 'default': 40.0, 'min': 10.0, 'max': 70.0, 'help': 'Normal: 36 – 50% (Valid: 10 – 70)'},
    'White blood cell count (cells/cumm)': {'label': 'WBC Count (cells/cumm)', 'default': 8000.0, 'min': 1000.0, 'max': 50000.0, 'help': 'Normal: 4,000 – 11,000 cells/cumm'},
    'Red blood cell count (millions/cumm)': {'label': 'RBC Count (millions/cumm)', 'default': 5.0, 'min': 1.0, 'max': 10.0, 'help': 'Normal: 4.2 – 5.9 million/cumm'},
    'Hypertension (yes/no)': {'label': 'Hypertension (High BP)', 'default': 'no', 'choices': [('no', 'No'), ('yes', 'Yes')]},
    'Diabetes mellitus (yes/no)': {'label': 'Diabetes Mellitus', 'default': 'no', 'choices': [('no', 'No'), ('yes', 'Yes')]},
    'Coronary artery disease (yes/no)': {'label': 'Coronary Artery Disease', 'default': 'no', 'choices': [('no', 'No'), ('yes', 'Yes')]},
    'Appetite (good/poor)': {'label': 'Appetite', 'default': 'good', 'choices': [('good', 'Good'), ('poor', 'Poor')]},
    'Pedal edema (yes/no)': {'label': 'Swelling in Feet / Ankles (Edema)', 'default': 'no', 'choices': [('no', 'No'), ('yes', 'Yes')]},
    'Anemia (yes/no)': {'label': 'Anemia', 'default': 'no', 'choices': [('no', 'No'), ('yes', 'Yes')]},
    'Estimated Glomerular Filtration Rate (eGFR)': {'label': 'eGFR (mL/min/1.73m²)', 'default': 90.0, 'min': 0.0, 'max': 200.0, 'help': 'Normal: ≥ 90 | Below 60 for 3+ months indicates reduced kidney filtration.'},
    'Urine protein-to-creatinine ratio': {'label': 'Urine Protein-to-Creatinine Ratio', 'default': 0.1, 'min': 0.0, 'max': 20.0, 'help': 'Normal: < 0.2 mg/mg (Valid: 0 – 20)'},
    'Urine output (ml/day)': {'label': 'Daily Urine Output (mL/day)', 'default': 1500.0, 'min': 0.0, 'max': 10000.0, 'help': 'Normal adult output: 800 – 2,000 mL/day'},
    'Serum albumin level': {'label': 'Serum Albumin (g/dL)', 'default': 4.0, 'min': 1.0, 'max': 7.0, 'help': 'Normal: 3.5 – 5.0 g/dL'},
    'Cholesterol level': {'label': 'Total Cholesterol (mg/dL)', 'default': 180.0, 'min': 50.0, 'max': 800.0, 'help': 'Desirable: < 200 mg/dL (Valid: 50 – 800)'},
    'Parathyroid hormone (PTH) level': {'label': 'PTH Level (pg/mL)', 'default': 30.0, 'min': 0.0, 'max': 2500.0, 'help': 'Normal: 10 – 65 pg/mL'},
    'Serum calcium level': {'label': 'Serum Calcium (mg/dL)', 'default': 9.5, 'min': 3.0, 'max': 15.0, 'help': 'Normal: 8.5 – 10.5 mg/dL'},
    'Serum phosphate level': {'label': 'Serum Phosphate (mg/dL)', 'default': 3.5, 'min': 1.0, 'max': 15.0, 'help': 'Normal: 2.5 – 4.5 mg/dL'},
    'Family history of chronic kidney disease': {'label': 'Family History of Kidney Disease', 'default': 'no', 'choices': [('no', 'No'), ('yes', 'Yes')]},
    'Smoking status': {'label': 'Smoking Status', 'default': 'no', 'choices': [('no', 'No'), ('yes', 'Yes')]},
    'Body Mass Index (BMI)': {'label': 'Body Mass Index (BMI)', 'default': 25.0, 'min': 10.0, 'max': 99.0, 'help': 'Healthy range: 18.5 – 24.9 | Valid: 10 – 99'},
    'Physical activity level': {'label': 'Physical Activity Level', 'default': 'moderate', 'choices': [('low', 'Low'), ('moderate', 'Moderate'), ('high', 'High')]},
    'Duration of diabetes mellitus (years)': {'label': 'Duration of Diabetes (Years)', 'default': 0, 'min': 0, 'max': 80, 'help': 'Range: 0 – 80 years (0 if not diabetic)'},
    'Duration of hypertension (years)': {'label': 'Duration of Hypertension (Years)', 'default': 0, 'min': 0, 'max': 80, 'help': 'Range: 0 – 80 years (0 if no high BP)'},
    'Cystatin C level': {'label': 'Cystatin C (mg/L)', 'default': 0.8, 'min': 0.1, 'max': 10.0, 'help': 'Normal: 0.5 – 1.0 mg/L (Sensitive kidney filtration marker)'},
    'Urinary sediment microscopy results': {'label': 'Urinary Sediment Microscopy', 'default': 'normal', 'choices': [('normal', 'Normal'), ('abnormal', 'Abnormal')]},
    'C-reactive protein (CRP) level': {'label': 'CRP Level (mg/L)', 'default': 1.0, 'min': 0.0, 'max': 500.0, 'help': 'Normal: < 3.0 mg/L (Inflammation marker)'},
    'Interleukin-6 (IL-6) level': {'label': 'IL-6 Level (pg/mL)', 'default': 2.0, 'min': 0.0, 'max': 500.0, 'help': 'Normal: < 7.0 pg/mL (Cytokine inflammation marker)'},
}


# Fallback generator for Breast Cancer and unmapped features
def get_feature_meta(feature_name):
    if feature_name in FEATURE_META:
        return FEATURE_META[feature_name]

    label = feature_name.replace('_', ' ').title()
    lower = label.lower()
    if 'mean' in lower or 'error' in lower or 'worst' in lower:
        return {
            'label': label,
            'default': 0.0,
            'min': 0.0,
            'help': 'FNA cell-nucleus metric from pathology biopsy report (Leave blank if unavailable).'
        }

    return {'label': label, 'default': 0}
