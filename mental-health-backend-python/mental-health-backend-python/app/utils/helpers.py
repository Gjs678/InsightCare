"""
Helper utility functions
"""
from datetime import datetime
from typing import List, Dict, Any, Optional
from .constants import (
    MOOD_KEYWORDS, SeverityLevels, TreatmentProgress
)

def calculate_average(scores: List[float]) -> float:
    """Calculate average of scores"""
    if not scores or len(scores) == 0:
        return 0.0
    return sum(scores) / len(scores)

def analyze_sentiment(text: str) -> Dict[str, Any]:
    """
    Analyze sentiment from journal text
    Returns sentiment score and detected keywords
    """
    if not text:
        return {
            'score': 0,
            'sentiment': 'neutral',
            'flags': []
        }
    
    lower_text = text.lower()
    flags = []
    score = 0
    matched_keywords = {
        'suicidal': [],
        'severely_negative': [],
        'negative': [],
        'positive': []
    }
    
    # Check for suicidal keywords (highest priority)
    suicidal_matches = [kw for kw in MOOD_KEYWORDS['SUICIDAL'] if kw in lower_text]
    if suicidal_matches:
        flags.append('suicidal_ideation')
        score -= 10 * len(suicidal_matches)
        matched_keywords['suicidal'] = suicidal_matches
    
    # Check for severely negative keywords
    severely_negative_matches = [kw for kw in MOOD_KEYWORDS['SEVERELY_NEGATIVE'] if kw in lower_text]
    if severely_negative_matches:
        flags.append('severe_distress')
        score -= 5 * len(severely_negative_matches)
        matched_keywords['severely_negative'] = severely_negative_matches
    
    # Check for negative keywords
    negative_matches = [kw for kw in MOOD_KEYWORDS['NEGATIVE'] if kw in lower_text]
    score -= 2 * len(negative_matches)
    matched_keywords['negative'] = negative_matches
    
    positive_matches = [kw for kw in MOOD_KEYWORDS['POSITIVE'] if kw in lower_text]
    score += 3 * len(positive_matches)
    matched_keywords['positive'] = positive_matches
    
    if 'suicidal_ideation' in flags:
        sentiment = 'critical'
    elif 'severe_distress' in flags:
        sentiment = 'severely_negative'
    elif score < -5:
        sentiment = 'negative'
    elif score > 5:
        sentiment = 'positive'
    else:
        sentiment = 'neutral'
    
    return {
        'score': score,
        'sentiment': sentiment,
        'flags': flags,
        'matched_keywords': matched_keywords
    }

def determine_patient_severity(mood_entries: List[Dict], recent_analysis: List[Dict]) -> str:
    """
    Determine patient severity level based on mood history and analysis
    """
    if not mood_entries or len(mood_entries) == 0:
        return SeverityLevels.YELLOW
    
    # Check for suicidal flags in recent analysis
    has_suicidal_flags = any(
        'suicidal_ideation' in entry.get('sentiment_analysis', {}).get('flags', [])
        for entry in recent_analysis
    ) if recent_analysis else False
    
    if has_suicidal_flags:
        return SeverityLevels.RED
    
    # Check for severe distress flags
    has_severe_distress = any(
        'severe_distress' in entry.get('sentiment_analysis', {}).get('flags', [])
        for entry in recent_analysis
    ) if recent_analysis else False
    
    # Calculate average mood score from recent entries
    recent_scores = [entry.get('mood_score', 0) for entry in mood_entries[:7]]
    avg_mood = calculate_average(recent_scores)
    
    # Check for consistently low mood
    consistently_low = all(score <= 4 for score in recent_scores[:5]) if len(recent_scores) >= 5 else False
    
    # Determine severity
    if has_severe_distress or avg_mood <= 3 or consistently_low:
        return SeverityLevels.RED
    elif avg_mood <= 5 or len([s for s in recent_scores if s <= 4]) >= 3:
        return SeverityLevels.YELLOW
    else:
        return SeverityLevels.GREEN

def calculate_treatment_progress(mood_entries: List[Dict]) -> str:
    """
    Calculate treatment progress based on mood trend
    """
    if not mood_entries or len(mood_entries) < 7:
        return TreatmentProgress.NO_CHANGE
    
    recent_week = mood_entries[:7]
    previous_week = mood_entries[7:14] if len(mood_entries) >= 14 else []
    
    if len(previous_week) < 7:
        return TreatmentProgress.NO_CHANGE
    
    recent_avg = calculate_average([e.get('mood_score', 0) for e in recent_week])
    previous_avg = calculate_average([e.get('mood_score', 0) for e in previous_week])
    
    difference = recent_avg - previous_avg
    
    if difference > 1:
        return TreatmentProgress.IMPROVING
    elif difference < -1:
        return TreatmentProgress.DECLINING
    elif abs(difference) <= 0.5:
        return TreatmentProgress.STABLE
    else:
        return TreatmentProgress.NO_CHANGE

def generate_treatment_recommendations(
    patient: Dict,
    mood_history: List[Dict],
    medication_effectiveness: Optional[List[Dict]] = None
) -> List[Dict]:
    """
    Generate treatment recommendations based on patient data
    """
    recommendations = []
    
    # Check mood progress
    progress = calculate_treatment_progress(mood_history)
    
    if progress == TreatmentProgress.DECLINING:
        recommendations.append({
            'type': 'urgent',
            'message': 'Patient showing declining mood trend. Consider adjusting treatment plan.',
            'action': 'Review current medications and therapy approach'
        })
    elif progress in [TreatmentProgress.NO_CHANGE, TreatmentProgress.STABLE]:
        recent_avg = calculate_average([e.get('mood_score', 0) for e in mood_history[:7]])
        if recent_avg < 5:
            recommendations.append({
                'type': 'moderate',
                'message': 'No significant improvement observed over past 2 weeks.',
                'action': 'Consider medication adjustment or increased therapy frequency'
            })
    
    # Check medication side effects
    if medication_effectiveness:
        severe_side_effects = [
            med for med in medication_effectiveness
            if any(se.get('severity') == 'severe' for se in med.get('side_effects', []))
        ]
        
        if severe_side_effects:
            med_names = ', '.join([m.get('medication_name', 'Unknown') for m in severe_side_effects])
            recommendations.append({
                'type': 'urgent',
                'message': 'Patient reporting severe side effects from medication.',
                'action': f'Review medications: {med_names}'
            })
    
    # Check for concerning patterns
    recent_moods = mood_history[:7]
    consistently_low = len([m for m in recent_moods if m.get('mood_score', 0) <= 4]) >= 5
    
    if consistently_low:
        recommendations.append({
            'type': 'moderate',
            'message': 'Patient reporting consistently low mood for 5+ days.',
            'action': 'Schedule urgent follow-up appointment'
        })
    
    # Check sleep patterns
    poor_sleep = len([m for m in recent_moods if m.get('sleep_hours', 8) < 5]) >= 4
    if poor_sleep:
        recommendations.append({
            'type': 'moderate',
            'message': 'Patient experiencing significant sleep disruption.',
            'action': 'Consider sleep medication or sleep hygiene counseling'
        })
    
    return recommendations

def format_datetime(dt: datetime) -> str:
    """Format datetime to ISO string"""
    if dt:
        return dt.isoformat()
    return None

def sanitize_patient_data(patient: Dict) -> Dict:
    """Remove sensitive fields from patient data"""
    sanitized = patient.copy()
    sanitized.pop('password', None)
    sanitized.pop('internal_notes', None)
    return sanitized

def generate_patient_summary(
    mood_entries: List[Dict],
    medications: List[Dict],
    appointments: List[Dict]
) -> Dict:
    """
    Generate patient summary for AI analysis
    """
    mood_scores = [e.get('mood_score', 0) for e in mood_entries]
    
    summary = {
        'total_mood_entries': len(mood_entries),
        'average_mood': round(calculate_average(mood_scores), 2),
        'mood_trend': calculate_treatment_progress(mood_entries),
        'recent_emotions': [],
        'common_triggers': [],
        'medication_count': len(medications),
        'appointment_count': len(appointments)
    }
    
    # Extract recent emotions
    emotion_counts = {}
    for entry in mood_entries[:14]:
        for emotion in entry.get('emotions', []):
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
    
    summary['recent_emotions'] = [
        {'emotion': emotion, 'count': count}
        for emotion, count in sorted(emotion_counts.items(), key=lambda x: x[1], reverse=True)[:5]
    ]
    
    # Extract common triggers
    trigger_counts = {}
    for entry in mood_entries:
        for trigger in entry.get('triggers_identified', []):
            trigger_counts[trigger] = trigger_counts.get(trigger, 0) + 1
    
    summary['common_triggers'] = [
        {'trigger': trigger, 'count': count}
        for trigger, count in sorted(trigger_counts.items(), key=lambda x: x[1], reverse=True)[:5]
    ]
    
    return summary

def calculate_correlation(x: List[float], y: List[float]) -> float:
    """Calculate Pearson correlation coefficient"""
    if not x or not y or len(x) != len(y) or len(x) == 0:
        return 0.0
    
    n = len(x)
    sum_x = sum(x)
    sum_y = sum(y)
    sum_xy = sum(xi * yi for xi, yi in zip(x, y))
    sum_x2 = sum(xi ** 2 for xi in x)
    sum_y2 = sum(yi ** 2 for yi in y)
    
    numerator = n * sum_xy - sum_x * sum_y
    denominator = ((n * sum_x2 - sum_x ** 2) * (n * sum_y2 - sum_y ** 2)) ** 0.5
    
    if denominator == 0:
        return 0.0
    
    return numerator / denominator
