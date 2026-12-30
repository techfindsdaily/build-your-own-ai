# From Colab to Ollama

After the **full** training run, keep the adapter, `metrics.json`, the base revision, the model card and the Apache-2.0 license and notices together. An adapter alone is not a model that can run by itself.

1. Run the Merge cell in Colab. Download `merged.zip` (several GB; RAM and disk needs vary) and unzip it into `merged`.
2. Install Ollama from https://ollama.com/download. First try the direct Safetensors import (it needs a version of Ollama that supports this model's architecture):
   `cd ollama && ollama create helpdesk-lab -f Modelfile.safetensors`
3. If the direct import is not supported, convert with llama.cpp (needs Git, Python, CMake, a compiler and free disk):
```bash
git clone https://github.com/ggml-org/llama.cpp.git
cd llama.cpp
git rev-parse HEAD # write down the exact commit you used
python3 -m venv .venv
source .venv/bin/activate # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python convert_hf_to_gguf.py /ABS/PATH/merged --outtype f16 --outfile /ABS/PATH/ollama/helpdesk-lab-F16.gguf
cmake -S . -B build
cmake --build build --config Release -j 4
./build/bin/llama-quantize /ABS/PATH/ollama/helpdesk-lab-F16.gguf /ABS/PATH/ollama/helpdesk-lab-Q4_K_M.gguf Q4_K_M
cd /ABS/PATH/ollama
ollama create helpdesk-lab -f Modelfile
ollama show --modelfile helpdesk-lab
```
On Windows the programs may be under `build/bin/Release`. Look at the chat template Ollama shows: the user and assistant markers and the stop words must match the base model. Do not force a template that does not fit.

4. Pull the small embedding model the search uses: `ollama pull all-minilm`.
5. Test the imported model on the held-out questions, first with the stored passages, then with a real search:
```bash
python ../training/eval_ollama.py
python ../training/eval_ollama.py --search
```
Converting and quantizing can change answers. Compare the real reports with the Colab numbers; do not claim they are equal, or better, without the evidence. Never open the Ollama port to the internet.
