import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

MODEL_NAME = "Qwen/Qwen2.5-0.5B-Instruct"
#r"C:\Users\konda\Desktop\Personal\ProfCode\models\Qwen"

class AIModel:

    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

        print(f"Loading model on: {self.device}")

        self.tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
        self.model = AutoModelForCausalLM.from_pretrained(MODEL_NAME, device_map="auto", torch_dtype=torch.float16
        )

        

        self.model.eval()

        print("AI model loaded successfully")

    def generate(self,prompt:str)->str:

         messages = [
            {
                "role": "system",
                "content": "You are an enterprise AI process analysis assistant."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]

         formatted_prompt = self.tokenizer.apply_chat_template(
              messages,
            tokenize=False,
            add_generation_prompt=True
         )

         inputs = self.tokenizer(
             formatted_prompt, return_tensors="pt").to(self.device
        )

         with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=512,
                temperature=0.2,
                do_sample=True
            )

            generated_tokens = outputs[0][inputs["input_ids"].shape[1]:]

            return self.tokenizer.decode(
            generated_tokens,
            skip_special_tokens=True
        )


ai_model = AIModel()

