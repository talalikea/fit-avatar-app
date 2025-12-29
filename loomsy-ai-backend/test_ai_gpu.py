import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

model_name = "gpt2"
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print("Using device:", device)

tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name).to(device)

prompt = "مرحبا، عم جرّب RTX 5070 مع مشروع الباكإند تبعي."
inputs = tokenizer(prompt, return_tensors="pt").to(device)

with torch.no_grad():
    output_ids = model.generate(
        **inputs,
        max_length=80,
        do_sample=True,
        top_p=0.9,
        temperature=0.8,
    )

text = tokenizer.decode(output_ids[0], skip_special_tokens=True)
print("\n=== الناتج ===")
print(text)
