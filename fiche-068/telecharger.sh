#!/usr/bin/env bash
# Fiche 68 : télécharge ce qui manque dans le cache (llama.cpp
# CPU, build b13603 ; Qwen3-0.6B en Q4_0 et Q8_0, dépôt ggml-org,
# licence Apache 2.0) et refuse tout fichier dont l'empreinte
# SHA-256 diffère de celle épinglée ici. Usage : telecharger.sh CACHE
set -euo pipefail
CACHE="$1"
GH=https://github.com/ggml-org/llama.cpp/releases/download/b13603
HF=https://huggingface.co/ggml-org/Qwen3-0.6B-GGUF/resolve/afe8ad3577aa22500b3cd1c880f153b3b0e1cae8
while read -r dossier url sha; do
  f="$CACHE/$dossier/$(basename "$url")"
  if [ ! -f "$f" ]; then
    mkdir -p "$CACHE/$dossier"
    curl -fsSL --retry 3 -o "$f.part" "$url"
    mv "$f.part" "$f"
  fi
  if ! echo "$sha  $f" | sha256sum -c --quiet - >/dev/null 2>&1; then
    echo "REFUS : empreinte SHA-256 différente pour $f" >&2
    exit 1
  fi
done <<EOF
llama-b13603 $GH/llama-b13603-bin-ubuntu-x64.tar.gz 6d45bc2528480e48b12708ca6432321987ffa984f7dbecbe53376ee93987e715
qwen3-0.6b $HF/Qwen3-0.6B-Q4_0.gguf da2572f16c06133561ce56accaa822216f2391ef4d37fba427801cd6736417d4
qwen3-0.6b $HF/Qwen3-0.6B-Q8_0.gguf 361cc68159042c36ebff7715dc5a2e4612153e88f3e9c9c234820849d6dc9e1d
EOF
# binaires extraits de l'archive vérifiée
L="$CACHE/llama-b13603"
if [ ! -x "$L/llama-b13603/llama-server" ]; then
  tar xzf "$L/llama-b13603-bin-ubuntu-x64.tar.gz" -C "$L"
fi
