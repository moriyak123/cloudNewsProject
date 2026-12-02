from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

model_name = "Michau/t5-base-en-generate-headline"

# הורדה למטמון המקומי
AutoTokenizer.from_pretrained(model_name)
AutoModelForSeq2SeqLM.from_pretrained(model_name)

print("Model downloaded and cached.")
