import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

MODEL_PATH = "C:/Users/tvzer/Desktop/Code/Proje/perfect_medicode"

# Model yükleme
model = AutoModelForCausalLM.from_pretrained(MODEL_PATH)
tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)

model.to("cuda" if torch.cuda.is_available() else "cpu")

def test_model(soru, model, tokenizer, max_length=100):
    input_text = f"Soru: {soru}\nCevap:"
    
    device = model.device
    inputs = tokenizer.encode(input_text, return_tensors="pt").to(device)
    
    with torch.no_grad():
        outputs = model.generate(
            inputs,
            max_length=len(inputs[0]) + max_length,
            temperature=0.7,
            top_p=0.9,
            do_sample=True,
            num_return_sequences=1,
            pad_token_id=tokenizer.eos_token_id,
            no_repeat_ngram_size=3,
            early_stopping=True
        )
    
    response = tokenizer.decode(outputs[0], skip_special_tokens=True)
    
    if "Cevap:" in response:
        return response.split("Cevap:")[-1].strip()
    else:
        return response.replace(input_text, "").strip()

# Örnek kullanım
while True:
    soru = input("Kullanıcı: ")
    if soru.lower() == "exit":
        print("Hoşçakalın!")
        break
    cevap = test_model(soru, model, tokenizer)
    print("Asistan:", cevap)

