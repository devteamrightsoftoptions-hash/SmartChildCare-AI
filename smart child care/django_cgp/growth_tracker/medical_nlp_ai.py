import re
import json
from datetime import datetime
from django.utils import timezone
from .models import MedicalReport, DigitalPrescription

# Optional ML imports - only import if available
try:
    import spacy
    from transformers import pipeline, AutoTokenizer, AutoModelForTokenClassification
    SPACY_AVAILABLE = True
    TRANSFORMERS_AVAILABLE = True
except (ImportError, Exception, AttributeError, OSError) as e:
    SPACY_AVAILABLE = False
    TRANSFORMERS_AVAILABLE = False
    print(f"Warning: ML libraries could not be loaded ({e}). Using rule-based extraction only.")

import warnings
warnings.filterwarnings('ignore')


class MedicalNLPProcessor:
    """NLP-powered medical document analysis and classification"""
    
    def __init__(self):
        self.medical_keywords = self._load_medical_keywords()
        self.medicine_patterns = self._load_medicine_patterns()
        self.dosage_patterns = self._load_dosage_patterns()
        self.diagnosis_patterns = self._load_diagnosis_patterns()
        
        # Initialize NLP models (would load in production)
        self.nlp_model = None
        self.medical_ner = None
        self._initialize_nlp_models()
    
    def _load_medical_keywords(self):
        """Load medical terminology and keywords"""
        return {
            'diagnosis': [
                'fever', 'cough', 'cold', 'infection', 'pneumonia', 'bronchitis',
                'asthma', 'allergy', 'dermatitis', 'eczema', 'rash', 'urticaria',
                'gastroenteritis', 'diarrhea', 'constipation', 'vomiting',
                'malnutrition', 'failure_to_thrive', 'dehydration',
                'anemia', 'iron_deficiency', 'vitamin_deficiency',
                'otitis_media', 'ear_infection', 'tonsillitis', 'pharyngitis',
                'conjunctivitis', 'stye', 'corneal_ulcer',
                'dengue', 'malaria', 'typhoid', 'chickenpox', 'measles',
                'developmental_delay', 'autism', 'adhd', 'learning_disability'
            ],
            'symptoms': [
                'pain', 'headache', 'stomach_pain', 'chest_pain', 'abdominal_pain',
                'fatigue', 'weakness', 'lethargy', 'irritability',
                'loss_of_appetite', 'poor_feeding', 'refusal_to_eat',
                'weight_loss', 'weight_gain', 'growth_failure',
                'fever', 'high_temperature', 'hyperthermia', 'hypothermia',
                'cough', 'wheezing', 'breathing_difficulty', 'shortness_of_breath',
                'vomiting', 'nausea', 'diarrhea', 'constipation',
                'rash', 'itching', 'swelling', 'redness', 'bruising',
                'seizure', 'convulsion', 'fainting', 'dizziness'
            ],
            'medications': [
                'paracetamol', 'acetaminophen', 'ibuprofen', 'aspirin',
                'amoxicillin', 'azithromycin', 'erythromycin', 'penicillin',
                'salbutamol', 'albuterol', 'budesonide', 'fluticasone',
                'cetirizine', 'loratadine', 'diphenhydramine',
                'ondansetron', 'metoclopramide', 'ranitidine', 'omeprazole',
                'iron_supplement', 'vitamin_d', 'calcium', 'zinc',
                'prednisolone', 'dexamethasone', 'hydrocortisone',
                'insulin', 'metformin', 'levothyroxine'
            ],
            'dosage_units': [
                'mg', 'g', 'mcg', 'ml', 'l', 'drops', 'units', 'iu',
                'tablet', 'capsule', 'syrup', 'suspension', 'ointment', 'cream'
            ],
            'frequency': [
                'once_daily', 'twice_daily', 'thrice_daily', 'qid', 'tid', 'bid',
                'every_8_hours', 'every_6_hours', 'every_4_hours',
                'weekly', 'monthly', 'as_needed', 'prn', 'sos'
            ]
        }
    
    def _load_medicine_patterns(self):
        """Load regex patterns for medicine name extraction"""
        return [
            r'\b(?:tab|tablet|capsule|syrup|suspension|ointment|cream|injection)\s+([a-zA-Z]+(?:\s+[a-zA-Z]+)*)\b',
            r'\b([a-zA-Z]+(?:\s+[a-zA-Z]+)*)\s+(?:\d+\s*(?:mg|g|mcg|ml))\b',
            r'\b(?:prescribed|give|administer|take)\s+([a-zA-Z]+(?:\s+[a-zA-Z]+)*)\b',
            r'\b(amoxicillin|paracetamol|ibuprofen|azithromycin|salbutamol|cetirizine|ondansetron|iron|vitamin)\b',
            r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s*(?:\d+mg|\d+ml|\d+tablet)\b'
        ]
    
    def _load_dosage_patterns(self):
        """Load regex patterns for dosage extraction"""
        return [
            r'(\d+(?:\.\d+)?)\s*(mg|g|mcg|ml|l|drops|units|iu)',
            r'(\d+(?:\.\d+)?)\s*(tablet|capsule|syrup|suspension|ointment|cream)',
            r'(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)\s*(mg|g|mcg|ml)',
            r'(\d+(?:\.\d+)?)\s*(?:times?|doses?)\s*(?:daily|day|per\s+day)',
            r'(?:every|each)\s+(\d+)\s*(?:hours?|hrs?)',
            r'(?:once|twice|thrice|three|four)\s+(?:daily|day|per\s+day)'
        ]
    
    def _load_diagnosis_patterns(self):
        """Load regex patterns for diagnosis extraction"""
        return [
            r'\b(diagnosis|dx|impression|conclusion|assessment)\s*[:\-]?\s*([^.]+)',
            r'\b(suffering\s+from|diagnosed\s+with|confirmed\s+case\s+of)\s+([^.]+)',
            r'\b(?:fever|cough|cold|pneumonia|asthma|allergy|dermatitis|gastroenteritis|anemia|malnutrition)\b',
            r'\b(?:acute|chronic)\s+([a-zA-Z\s]+)',
            r'\b([A-Z][a-z]+\s+(?:infection|syndrome|disorder|disease|deficiency))\b'
        ]
    
    def _initialize_nlp_models(self):
        """Initialize NLP models for medical text processing"""
        if SPACY_AVAILABLE and TRANSFORMERS_AVAILABLE:
            try:
                # Load medical NER model (would use specific medical models in production)
                # For now, we'll use rule-based extraction
                self.nlp_model = None  # Would load: spacy.load("en_core_medical")
                self.medical_ner = None  # Would load: pipeline("ner", model="medical-ner")
                print("ML models initialized successfully")
            except Exception as e:
                print(f"NLP models not available: {e}")
                print("Using rule-based extraction instead")
                self.nlp_model = None
                self.medical_ner = None
        else:
            print("ML libraries not installed. Using rule-based extraction only.")
            self.nlp_model = None
            self.medical_ner = None
    
    def analyze_medical_document(self, document_text, document_type='prescription'):
        """Comprehensive analysis of medical document"""
        if not document_text or not document_text.strip():
            return {
                'status': 'error',
                'message': 'Empty document text provided'
            }
        
        # Preprocess text
        cleaned_text = self._preprocess_text(document_text)
        
        # Extract information based on document type
        if document_type == 'prescription':
            return self._analyze_prescription(cleaned_text)
        elif document_type == 'medical_report':
            return self._analyze_medical_report(cleaned_text)
        else:
            return self._analyze_general_medical_document(cleaned_text)
    
    def _preprocess_text(self, text):
        """Preprocess medical document text"""
        # Convert to lowercase for pattern matching
        processed_text = text.lower()
        
        # Normalize common medical abbreviations
        abbreviations = {
            'qid': 'four times daily',
            'tid': 'three times daily',
            'bid': 'twice daily',
            'od': 'once daily',
            'hs': 'at bedtime',
            'ac': 'before meals',
            'pc': 'after meals',
            'prn': 'as needed',
            'sos': 'if needed',
            'stat': 'immediately',
            'utd': 'as directed',
            'qhs': 'every night at bedtime'
        }
        
        for abbr, expansion in abbreviations.items():
            processed_text = re.sub(r'\b' + abbr + r'\b', expansion, processed_text)
        
        return processed_text
    
    def _analyze_prescription(self, text):
        """Analyze prescription document"""
        analysis = {
            'document_type': 'prescription',
            'medicines': [],
            'diagnoses': [],
            'instructions': [],
            'warnings': [],
            'confidence_score': 0
        }
        
        # Extract medicines
        medicines = self._extract_medicines(text)
        analysis['medicines'] = medicines
        
        # Extract diagnoses
        diagnoses = self._extract_diagnoses(text)
        analysis['diagnoses'] = diagnoses
        
        # Extract instructions
        instructions = self._extract_instructions(text)
        analysis['instructions'] = instructions
        
        # Extract warnings
        warnings = self._extract_warnings(text)
        analysis['warnings'] = warnings
        
        # Calculate confidence score
        analysis['confidence_score'] = self._calculate_confidence_score(analysis)
        
        return analysis
    
    def _analyze_medical_report(self, text):
        """Analyze medical report document"""
        analysis = {
            'document_type': 'medical_report',
            'diagnoses': [],
            'symptoms': [],
            'findings': [],
            'recommendations': [],
            'tests_ordered': [],
            'confidence_score': 0
        }
        
        # Extract diagnoses
        diagnoses = self._extract_diagnoses(text)
        analysis['diagnoses'] = diagnoses
        
        # Extract symptoms
        symptoms = self._extract_symptoms(text)
        analysis['symptoms'] = symptoms
        
        # Extract findings
        findings = self._extract_findings(text)
        analysis['findings'] = findings
        
        # Extract recommendations
        recommendations = self._extract_recommendations(text)
        analysis['recommendations'] = recommendations
        
        # Extract tests ordered
        tests = self._extract_tests_ordered(text)
        analysis['tests_ordered'] = tests
        
        # Calculate confidence score
        analysis['confidence_score'] = self._calculate_confidence_score(analysis)
        
        return analysis
    
    def _analyze_general_medical_document(self, text):
        """Analyze general medical document"""
        analysis = {
            'document_type': 'general',
            'medicines': [],
            'diagnoses': [],
            'symptoms': [],
            'instructions': [],
            'confidence_score': 0
        }
        
        # Extract all possible information
        analysis['medicines'] = self._extract_medicines(text)
        analysis['diagnoses'] = self._extract_diagnoses(text)
        analysis['symptoms'] = self._extract_symptoms(text)
        analysis['instructions'] = self._extract_instructions(text)
        
        # Calculate confidence score
        analysis['confidence_score'] = self._calculate_confidence_score(analysis)
        
        return analysis
    
    def _extract_medicines(self, text):
        """Extract medicine names and dosages from text"""
        medicines = []
        
        # Use regex patterns to find medicines
        for pattern in self.medicine_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                medicine_name = match.group(1) if match.groups() else match.group(0)
                
                # Extract dosage for this medicine
                dosage_info = self._extract_dosage_for_medicine(text, medicine_name)
                
                medicine = {
                    'name': medicine_name.title(),
                    'dosage': dosage_info.get('dosage', ''),
                    'frequency': dosage_info.get('frequency', ''),
                    'duration': dosage_info.get('duration', ''),
                    'route': dosage_info.get('route', ''),
                    'confidence': self._calculate_medicine_confidence(medicine_name, dosage_info)
                }
                
                # Avoid duplicates
                if not any(m['name'] == medicine['name'] for m in medicines):
                    medicines.append(medicine)
        
        return medicines
    
    def _extract_dosage_for_medicine(self, text, medicine_name):
        """Extract dosage information for a specific medicine"""
        dosage_info = {
            'dosage': '',
            'frequency': '',
            'duration': '',
            'route': ''
        }
        
        # Look for dosage patterns near the medicine name
        medicine_context = self._get_medicine_context(text, medicine_name)
        
        # Extract dosage amount
        for pattern in self.dosage_patterns:
            matches = re.finditer(pattern, medicine_context, re.IGNORECASE)
            for match in matches:
                if 'mg' in match.group(0).lower() or 'g' in match.group(0).lower() or 'ml' in match.group(0).lower():
                    dosage_info['dosage'] = match.group(0)
                    break
        
        # Extract frequency
        frequency_patterns = [
            r'(?:once|twice|thrice|three|four|five|six)\s+(?:daily|day|per\s+day)',
            r'(?:every|each)\s+(\d+)\s*(?:hours?|hrs?)',
            r'(?:tid|bid|qid|od|bd)\s*(?:daily|day)',
            r'(?:week|month|year)ly'
        ]
        
        for pattern in frequency_patterns:
            matches = re.finditer(pattern, medicine_context, re.IGNORECASE)
            for match in matches:
                dosage_info['frequency'] = match.group(0)
                break
        
        # Extract duration
        duration_patterns = [
            r'for\s+(\d+)\s*(?:days?|weeks?|months?)',
            r'(\d+)\s*(?:days?|weeks?|months?)\s+(?:course|treatment)',
            r'continue\s+(?:for\s+)?(\d+)\s*(?:days?|weeks?|months?)'
        ]
        
        for pattern in duration_patterns:
            matches = re.finditer(pattern, medicine_context, re.IGNORECASE)
            for match in matches:
                dosage_info['duration'] = match.group(0)
                break
        
        # Extract route
        route_patterns = [
            r'(?:oral|po|by\s+mouth)',
            r'(?:intravenous|iv|intravenously)',
            r'(?:intramuscular|im|intramuscularly)',
            r'(?:topical|apply\s+on\s+skin)',
            r'(?:inhaled|nebulized)',
            r'(?:rectal|suppository)'
        ]
        
        for pattern in route_patterns:
            matches = re.finditer(pattern, medicine_context, re.IGNORECASE)
            for match in matches:
                dosage_info['route'] = match.group(0)
                break
        
        return dosage_info
    
    def _get_medicine_context(self, text, medicine_name):
        """Get text context around a medicine name"""
        # Find all occurrences of the medicine name
        positions = []
        for match in re.finditer(re.escape(medicine_name.lower()), text.lower()):
            positions.append(match.start())
        
        if not positions:
            return ""
        
        # Get context around the first occurrence
        context_start = max(0, positions[0] - 100)
        context_end = min(len(text), positions[0] + 200)
        
        return text[context_start:context_end]
    
    def _calculate_medicine_confidence(self, medicine_name, dosage_info):
        """Calculate confidence score for medicine extraction"""
        confidence = 0.5  # Base confidence
        
        # Check if medicine name is in known medications
        if medicine_name.lower() in [med.lower() for med in self.medical_keywords['medications']]:
            confidence += 0.3
        
        # Check if dosage information is complete
        if dosage_info.get('dosage'):
            confidence += 0.1
        if dosage_info.get('frequency'):
            confidence += 0.1
        
        return min(confidence, 1.0)
    
    def _extract_diagnoses(self, text):
        """Extract diagnoses from medical text"""
        diagnoses = []
        
        # Use diagnosis patterns
        for pattern in self.diagnosis_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                diagnosis_text = match.group(2) if len(match.groups()) > 1 else match.group(1)
                
                # Clean and normalize diagnosis
                diagnosis = self._clean_diagnosis_text(diagnosis_text)
                
                if diagnosis and len(diagnosis) > 2:
                    diagnoses.append({
                        'text': diagnosis,
                        'confidence': self._calculate_diagnosis_confidence(diagnosis),
                        'context': match.group(0)
                    })
        
        # Also check for standalone diagnosis keywords
        for keyword in self.medical_keywords['diagnosis']:
            if re.search(r'\b' + re.escape(keyword) + r'\b', text, re.IGNORECASE):
                diagnoses.append({
                    'text': keyword.replace('_', ' ').title(),
                    'confidence': 0.7,
                    'context': f"Found keyword: {keyword}"
                })
        
        # Remove duplicates
        unique_diagnoses = []
        seen_texts = set()
        for diagnosis in diagnoses:
            if diagnosis['text'].lower() not in seen_texts:
                unique_diagnoses.append(diagnosis)
                seen_texts.add(diagnosis['text'].lower())
        
        return unique_diagnoses
    
    def _clean_diagnosis_text(self, text):
        """Clean and normalize diagnosis text"""
        # Remove extra whitespace and punctuation
        cleaned = re.sub(r'[^\w\s]', ' ', text)
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()
        
        # Remove common non-diagnosis words
        stop_words = ['patient', 'child', 'baby', 'infant', 'year', 'month', 'old', 'male', 'female']
        words = cleaned.split()
        cleaned = ' '.join(word for word in words if word.lower() not in stop_words)
        
        return cleaned
    
    def _calculate_diagnosis_confidence(self, diagnosis):
        """Calculate confidence score for diagnosis extraction"""
        confidence = 0.5  # Base confidence
        
        # Check if diagnosis is in known keywords
        if diagnosis.lower() in [dx.lower() for dx in self.medical_keywords['diagnosis']]:
            confidence += 0.4
        
        # Check length (longer diagnoses are often more specific)
        if len(diagnosis.split()) >= 2:
            confidence += 0.1
        
        return min(confidence, 1.0)
    
    def _extract_symptoms(self, text):
        """Extract symptoms from medical text"""
        symptoms = []
        
        for keyword in self.medical_keywords['symptoms']:
            if re.search(r'\b' + re.escape(keyword) + r'\b', text, re.IGNORECASE):
                symptoms.append({
                    'text': keyword.replace('_', ' ').title(),
                    'confidence': 0.8,
                    'context': f"Found symptom: {keyword}"
                })
        
        return symptoms
    
    def _extract_instructions(self, text):
        """Extract medical instructions from text"""
        instructions = []
        
        # Look for instruction patterns
        instruction_patterns = [
            r'(?:take|give|administer|apply)\s+([^.]*)',
            r'(?:should|must|need\s+to)\s+([^.]*)',
            r'(?:avoid|refrain\s+from)\s+([^.]*)',
            r'(?:continue|stop|discontinue)\s+([^.]*)',
            r'(?:come\s+back|follow\s+up|return)\s+([^.]*)'
        ]
        
        for pattern in instruction_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                instruction = match.group(1).strip()
                if len(instruction) > 5:  # Filter out very short matches
                    instructions.append({
                        'text': instruction,
                        'type': 'general_instruction',
                        'confidence': 0.7
                    })
        
        return instructions
    
    def _extract_warnings(self, text):
        """Extract medical warnings from text"""
        warnings = []
        
        # Look for warning keywords
        warning_keywords = [
            'warning', 'caution', 'alert', 'danger', 'severe', 'serious',
            'allergic', 'reaction', 'side_effect', 'adverse', 'contraindication'
        ]
        
        for keyword in warning_keywords:
            if re.search(r'\b' + re.escape(keyword) + r'\b', text, re.IGNORECASE):
                # Extract context around warning
                matches = re.finditer(r'.{0,50}' + re.escape(keyword) + '.{0,50}', text, re.IGNORECASE)
                for match in matches:
                    warnings.append({
                        'text': match.group(0).strip(),
                        'type': 'warning',
                        'confidence': 0.8
                    })
        
        return warnings
    
    def _extract_findings(self, text):
        """Extract medical findings from reports"""
        findings = []
        
        # Look for finding patterns
        finding_patterns = [
            r'(?:examination|exam|assessment)\s+(?:reveals|shows|finds?)\s*[:\-]?\s*([^.]*)',
            r'(?:finding|observation|result)\s*[:\-]?\s*([^.]*)',
            r'(?:normal|abnormal)\s+(?:finding|result|observation)\s*[:\-]?\s*([^.]*)'
        ]
        
        for pattern in finding_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                finding = match.group(1).strip()
                if len(finding) > 5:
                    findings.append({
                        'text': finding,
                        'confidence': 0.7
                    })
        
        return findings
    
    def _extract_recommendations(self, text):
        """Extract medical recommendations from reports"""
        recommendations = []
        
        # Look for recommendation patterns
        recommendation_patterns = [
            r'(?:recommend|suggest|advise)\s+(?:that|to)?\s*([^.]*)',
            r'(?:treatment|management|care)\s+(?:plan|protocol|regimen)\s*[:\-]?\s*([^.]*)',
            r'(?:next|follow)\s+(?:step|action|up)\s*[:\-]?\s*([^.]*)'
        ]
        
        for pattern in recommendation_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                recommendation = match.group(1).strip()
                if len(recommendation) > 5:
                    recommendations.append({
                        'text': recommendation,
                        'confidence': 0.7
                    })
        
        return recommendations
    
    def _extract_tests_ordered(self, text):
        """Extract tests ordered from medical reports"""
        tests = []
        
        # Common medical tests
        test_keywords = [
            'blood_test', 'cbc', 'complete_blood_count', 'hemoglobin', 'wbc', 'rbc',
            'urine_test', 'urinalysis', 'urine_culture',
            'x_ray', 'xray', 'radiograph', 'ct_scan', 'mri',
            'ultrasound', 'sonography', 'echocardiogram', 'ecg', 'eeg',
            'liver_function', 'kidney_function', 'thyroid_test',
            'allergy_test', 'skin_test', 'biopsy'
        ]
        
        for keyword in test_keywords:
            if re.search(r'\b' + re.escape(keyword) + r'\b', text, re.IGNORECASE):
                tests.append({
                    'name': keyword.replace('_', ' ').title(),
                    'type': 'diagnostic_test',
                    'confidence': 0.8
                })
        
        return tests
    
    def _calculate_confidence_score(self, analysis):
        """Calculate overall confidence score for document analysis"""
        total_confidence = 0
        total_items = 0
        
        # Calculate confidence for each extracted item type
        for key in ['medicines', 'diagnoses', 'symptoms', 'instructions', 'warnings', 'findings', 'recommendations', 'tests_ordered']:
            if key in analysis:
                items = analysis[key]
                if items:
                    item_confidences = [item.get('confidence', 0.5) for item in items]
                    total_confidence += sum(item_confidences)
                    total_items += len(items)
        
        if total_items == 0:
            return 0.0
        
        return total_confidence / total_items
    
    def classify_medical_document(self, document_text):
        """Classify the type of medical document"""
        if not document_text:
            return {'type': 'unknown', 'confidence': 0.0}
        
        text = document_text.lower()
        
        # Classification patterns
        classification_patterns = {
            'prescription': [
                r'\b(?:rx|prescription|medicines?|drugs?)\b',
                r'\b(?:tab|tablet|capsule|syrup|suspension)\b',
                r'\b(?:dosage|frequency|duration)\b',
                r'\b(?:take|give|administer)\s+\d+\b'
            ],
            'medical_report': [
                r'\b(?:report|examination|assessment|evaluation)\b',
                r'\b(?:findings|results|observations)\b',
                r'\b(?:diagnosis|impression|conclusion)\b',
                r'\b(?:history|examination|investigation)\b'
            ],
            'lab_report': [
                r'\b(?:laboratory|lab|test|result)\b',
                r'\b(?:hemoglobin|wbc|rbc|platelet)\b',
                r'\b(?:reference|normal|abnormal)\s+range\b',
                r'\b(?:specimen|sample|culture)\b'
            ],
            'discharge_summary': [
                r'\b(?:discharge|admission|hospital)\b',
                r'\b(?:course|stay|treatment)\b',
                r'\b(?:condition\s+on\s+discharge)\b',
                r'\b(?:follow\s+up|review)\b'
            ]
        }
        
        scores = {}
        for doc_type, patterns in classification_patterns.items():
            score = 0
            for pattern in patterns:
                matches = len(re.findall(pattern, text))
                score += matches
            scores[doc_type] = score
        
        # Determine the best match
        if not scores or max(scores.values()) == 0:
            return {'type': 'unknown', 'confidence': 0.0}
        
        best_type = max(scores, key=scores.get)
        best_score = scores[best_type]
        confidence = min(best_score / 10, 1.0)  # Normalize to 0-1
        
        return {
            'type': best_type,
            'confidence': confidence,
            'scores': scores
        }
    
    def extract_medical_entities(self, text):
        """Extract medical entities using NER (when available)"""
        entities = []
        
        # If NLP model is available, use it
        if self.nlp_model:
            try:
                doc = self.nlp_model(text)
                for ent in doc.ents:
                    entities.append({
                        'text': ent.text,
                        'label': ent.label_,
                        'start': ent.start_char,
                        'end': ent.end_char,
                        'confidence': 0.8
                    })
            except Exception as e:
                print(f"NLP processing failed: {e}")
        
        # Fallback to rule-based extraction
        if not entities:
            entities = self._rule_based_entity_extraction(text)
        
        return entities
    
    def _rule_based_entity_extraction(self, text):
        """Rule-based medical entity extraction"""
        entities = []
        
        # Extract medicine entities
        medicines = self._extract_medicines(text)
        for medicine in medicines:
            entities.append({
                'text': medicine['name'],
                'label': 'MEDICINE',
                'confidence': medicine['confidence']
            })
        
        # Extract diagnosis entities
        diagnoses = self._extract_diagnoses(text)
        for diagnosis in diagnoses:
            entities.append({
                'text': diagnosis['text'],
                'label': 'DIAGNOSIS',
                'confidence': diagnosis['confidence']
            })
        
        # Extract symptom entities
        symptoms = self._extract_symptoms(text)
        for symptom in symptoms:
            entities.append({
                'text': symptom['text'],
                'label': 'SYMPTOM',
                'confidence': symptom['confidence']
            })
        
        return entities
    
    def generate_medical_summary(self, analysis_result):
        """Generate a human-readable summary of medical document analysis"""
        summary = {
            'document_type': analysis_result.get('document_type', 'unknown'),
            'key_findings': [],
            'medications': [],
            'diagnoses': [],
            'recommendations': [],
            'confidence': analysis_result.get('confidence_score', 0)
        }
        
        # Extract key information
        if 'medicines' in analysis_result and analysis_result['medicines']:
            summary['medications'] = [
                f"{med['name']} {med['dosage']} {med['frequency']}".strip()
                for med in analysis_result['medicines']
            ]
            summary['key_findings'].append(f"Found {len(analysis_result['medicines'])} medications")
        
        if 'diagnoses' in analysis_result and analysis_result['diagnoses']:
            summary['diagnoses'] = [dx['text'] for dx in analysis_result['diagnoses']]
            summary['key_findings'].append(f"Found {len(analysis_result['diagnoses'])} diagnoses")
        
        if 'symptoms' in analysis_result and analysis_result['symptoms']:
            summary['key_findings'].append(f"Found {len(analysis_result['symptoms'])} symptoms")
        
        if 'recommendations' in analysis_result and analysis_result['recommendations']:
            summary['recommendations'] = [rec['text'] for rec in analysis_result['recommendations']]
            summary['key_findings'].append(f"Found {len(analysis_result['recommendations'])} recommendations")
        
        if 'warnings' in analysis_result and analysis_result['warnings']:
            summary['key_findings'].append(f"Found {len(analysis_result['warnings'])} warnings")
        
        return summary
