import pyttsx3
from googletrans import Translator

def speak(text):
    engine = pyttsx3.init()
    engine.setProperty('rate', 150)
    voices = engine.getProperty('voices')
    engine.setProperty('voices', voices[0].id)
    engine.say (text)
    engine.runAndWait()

def translate_text(text, target_language):
    translator = Translator()
    translation = translator.translate(text, dest= target_language)

    print("Translated text:", translation.text)
    return translation.text

def display_language_option():
    print("\nAvailable International Languages: ")
    print("1. French (fr)")
    print("2. German (de)")
    print("3. Spain (es)")
    print("4. Itali (it)")
    print("5. Portuguese (pt)")
    choice = input("Enter the language you want: ")
    language_dict={
        "1": "fr",
        "2": "de",
        "3": "es",
        "4": "it",
        "5": "pt"
    }
    return language_dict.get(choice,"fr")

def main():
    target_language = display_language_option()
    original_text = input("\nEnter text in english")
    if original_text:
        translated_text = translate_text(original_text,target_language)
        speak(translate_text)
        print("Translation spoken out!")
main()
    


