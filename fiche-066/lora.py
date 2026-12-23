import torch
from peft import LoraConfig, get_peft_model
from transformers import (
    LlamaConfig, LlamaForCausalLM)

torch.manual_seed(48)
# 1. Un petit modèle de langage, poids au hasard
#    (architecture de type Llama, en réduit)
#    256 = hidden_size, la taille des vecteurs
config = LlamaConfig(
    vocab_size=8000, hidden_size=256,
    intermediate_size=704, num_hidden_layers=4,
    num_attention_heads=4, num_key_value_heads=4)
modele = LlamaForCausalLM(config)

# 2. LoRA : tout le modèle est gelé ; à côté des
#    matrices q et v de l'attention (256 x 256)
#    s'ajoutent B (256 x r) et A (r x 256), r = 8
lora = LoraConfig(r=8, lora_alpha=16,
                  target_modules=["q_proj",
                                  "v_proj"],
                  lora_dropout=0.05,
                  # prédire le mot suivant
                  task_type="CAUSAL_LM")
modele = get_peft_model(modele, lora)
a, tout = modele.get_nb_trainable_parameters()
# {a:_} : 32_768 ; puis espaces, virgule
print(f"entraînables : {a:_} sur {tout:_}"
      f" ({100 * a / tout:.2f} %)".replace("_", " ")
      .replace(".", ","))

# 3. Ce qui apprend : 4 couches x 2 matrices
#    x r x (256 + 256) = 32 768 nombres
appris = [nom for nom, p
          in modele.named_parameters()
          if p.requires_grad]
print(len(appris), "tenseurs appris, dont :")
print(appris[0].split("layers.")[1])
