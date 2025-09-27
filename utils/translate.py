from deep_translator import GoogleTranslator
import requests
import time

# Alternative translation service
try:
    from translate import Translator
    HAS_TRANSLATE_LIB = True
except ImportError:
    HAS_TRANSLATE_LIB = False

def simple_translation_fallback(text: str, target_lang: str) -> str:
    """
    Simple fallback translation using basic word mapping for common terms.
    """
    # Basic word mappings for common policy terms

    hindi_mappings = {
        "state": "राज्य",
        "government": "सरकार", 
        "constitution": "संविधान",
        "rights": "अधिकार",
        "duties": "कर्तव्य",
        "citizens": "नागरिक",
        "education": "शिक्षा",
        "health": "स्वास्थ्य",
        "welfare": "कल्याण",
        "children": "बच्चे",
        "women": "महिलाएं",
        "employment": "रोजगार",
        "agriculture": "कृषि",
        "development": "विकास",
        "policy": "नीति",
        "law": "कानून",
        "justice": "न्याय",
        "freedom": "स्वतंत्रता",
        "equality": "समानता",
        "democracy": "लोकतंत्र",
        "parliament": "संसद",
        "assembly": "विधानसभा",
        "minister": "मंत्री",
        "prime minister": "प्रधानमंत्री",
        "president": "राष्ट्रपति",
        "governor": "राज्यपाल",
        "court": "अदालत",
        "supreme court": "सुप्रीम कोर्ट",
        "high court": "हाई कोर्ट",
        "local": "स्थानीय",
        "village": "गांव",
        "panchayat": "पंचायत",
        "urban": "शहरी",
        "rural": "ग्रामीण",
        "security": "सुरक्षा",
        "army": "सेना",
        "police": "पुलिस",
        "tax": "कर",
        "budget": "बजट",
        "economy": "अर्थव्यवस्था",
        "finance": "वित्त",
        "bank": "बैंक",
        "scheme": "योजना",
        "technology": "प्रौद्योगिकी",
        "environment": "पर्यावरण",
        "energy": "ऊर्जा",
        "water": "पानी",
        "food": "भोजन",
        "transport": "परिवहन",
        "road": "सड़क",
        "railway": "रेलवे",
        "rights of women": "महिला अधिकार",
        "rights of children": "बच्चों के अधिकार",
        "reservation": "आरक्षण",
        "service": "सेवा",
        "public": "जनता",
        "official": "अधिकारी",
    }

    marathi_mappings = {
        "state": "राज्य",
        "government": "सरकार",
        "constitution": "घटना", 
        "rights": "अधिकार",
        "duties": "कर्तव्य",
        "citizens": "नागरिक",
        "education": "शिक्षण",
        "health": "आरोग्य",
        "welfare": "कल्याण",
        "children": "मुले",
        "women": "स्त्रिया",
        "employment": "रोजगार",
        "agriculture": "शेती",
        "development": "विकास",
        "policy": "धोरण",
        "law": "कायदा",
        "justice": "न्याय",
        "freedom": "स्वातंत्र्य",
        "equality": "समानता",
        "democracy": "लोकशाही",
        "parliament": "संसद",
        "assembly": "विधानसभा",
        "minister": "मंत्री",
        "prime minister": "पंतप्रधान",
        "president": "राष्ट्रपती",
        "governor": "राज्यपाल",
        "court": "न्यायालय",
        "supreme court": "सर्वोच्च न्यायालय",
        "high court": "उच्च न्यायालय",
        "local": "स्थानिक",
        "village": "गाव",
        "panchayat": "पंचायत",
        "urban": "शहरी",
        "rural": "ग्रामीण",
        "security": "सुरक्षा",
        "army": "सेना",
        "police": "पोलीस",
        "tax": "कर",
        "budget": "अंदाजपत्रक",
        "economy": "अर्थव्यवस्था",
        "finance": "अर्थ",
        "bank": "बँक",
        "scheme": "योजना",
        "technology": "तंत्रज्ञान",
        "environment": "पर्यावरण",
        "energy": "ऊर्जा",
        "water": "पाणी",
        "food": "अन्न",
        "transport": "वाहतूक",
        "road": "रस्ता",
        "railway": "रेल्वे",
        "rights of women": "महिला हक्क",
        "rights of children": "बाल हक्क",
        "reservation": "आरक्षण",
        "service": "सेवा",
        "public": "जनता",
        "official": "अधिकृत",
    }

    
    mappings = hindi_mappings if target_lang == "hi" else marathi_mappings
    
    # Simple word replacement for common terms
    result = text
    for english, translation in mappings.items():
        result = result.replace(english, f"{english} ({translation})")
    
    return result

def translate_with_fallback(text: str, target_lang: str) -> str:
    """
    Translates text with multiple fallback methods.
    """
    # Method 1: Try Google Translate (deep-translator)
    try:
        translator = GoogleTranslator(source='auto', target=target_lang)
        result = translator.translate(text)
        if result and result.strip():
            return result
    except Exception as e:
        print(f"Google Translate (deep-translator) failed: {e}")
    
    # Method 2: Try alternative translate library
    if HAS_TRANSLATE_LIB:
        try:
            translator = Translator(to_lang=target_lang)
            result = translator.translate(text)
            if result and result.strip():
                return result
        except Exception as e:
            print(f"Alternative translate library failed: {e}")
    
    # Method 3: Fallback to simple word mapping
    return simple_translation_fallback(text, target_lang)

def translate_to_hindi(text: str) -> str:
    """
    Translates given text to Hindi using multiple methods with fallback.
    """
    return translate_with_fallback(text, "hi")

def translate_to_marathi(text: str) -> str:
    """
    Translates given text to Marathi using multiple methods with fallback.
    """
    return translate_with_fallback(text, "mr")
