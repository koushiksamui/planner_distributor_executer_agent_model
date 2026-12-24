# AppWorld and vLLM setup

Reference for TODO Step 7. Run the commands yourself, one at a time, and look up any you do not understand. Start each block from the project folder.

AppWorld and vLLM each need their own conda environment because their packages conflict.

**Checked on 2026-12-24:** the `appworld` and `vllm` environments and the large model are already installed. The AppWorld task data was not found. So do not create the environments again. In part 1, do only this from the project folder, then start the server:

```bash
conda activate appworld
export APPWORLD_ROOT="$PWD/code/data/raw/appworld"
mkdir -p "$APPWORLD_ROOT"
cd "$APPWORLD_ROOT"
appworld download data
appworld verify tasks --num-processes 8
```

The rest of part 1 is for a new machine, or if `verify` fails.

## 1. AppWorld (`appworld`, Linux host)

Packages are pinned to 2026-09-04 because newer FastAPI, SQLAlchemy and Pydantic break this AppWorld version.

```bash
export APPWORLD_ROOT="$PWD/code/data/raw/appworld"
mkdir -p "$APPWORLD_ROOT"
conda create -y -n appworld python=3.11
conda activate appworld

COMMIT=42b5bcf3cd334fee33f0c37c02070a9f5807add5
SRC="$(mktemp -d)"
GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/StonyBrookNLP/appworld "$SRC/appworld"
cd "$SRC/appworld"
git checkout "$COMMIT"
```

git-lfs is not installed on this host, so fetch the two bundles and check them. Both must print `OK`:

```bash
for f in src/appworld/.source/{apps,tests}.bundle; do
  want="$(git show "HEAD:$f" | sed -n 's/^oid sha256://p')"
  curl -fL --retry 5 -o "$f" "https://media.githubusercontent.com/media/StonyBrookNLP/appworld/$COMMIT/$f"
  echo "$want  $f" | sha256sum -c -
done
```

Install, then download and verify the data:

```bash
pip install uv
uv pip install --python "$(command -v python)" --exclude-newer 2026-09-04 . ./experiments "pydantic==2.12.*"
cd "$APPWORLD_ROOT"
appworld install
appworld download data          # skip if data/ already exists
appworld verify tasks --num-processes 8
```

Start the server in its own terminal:

```bash
conda activate appworld
export APPWORLD_ROOT="$PWD/code/data/raw/appworld"
cd "$APPWORLD_ROOT"
python -m uvicorn appworld.serve.environment:app --host 127.0.0.1 --port 8000
```

Do not use `appworld serve environment` on this shared host. It listens on all interfaces and runs any code it is sent, as you.

## 2. vLLM (`vllm`, Linux host)

This host has CUDA 12.8 and glibc 2.28, so use the `+cu129` build. `llguidance` is compiled locally.

```bash
conda create -y -n vllm python=3.12
conda activate vllm
pip install --only-binary=:all: --no-binary=llguidance \
  "https://github.com/vllm-project/vllm/releases/download/v0.25.0/vllm-0.25.0%2Bcu129-cp38-abi3-manylinux_2_28_x86_64.whl" \
  "torch==2.11.0+cu129" --extra-index-url https://download.pytorch.org/whl/cu129
pip uninstall -y torchcodec    # video only; its build does not load on this host and stops vLLM
```

Download the model (21.9 GB). Rerun the command if the connection drops:

```bash
conda activate <your-env>    # needs the huggingface_hub package
HF_HUB_DISABLE_XET=1 hf download QuantTrio/Qwen3.6-27B-AWQ
```

Start the server in its own terminal. Choose a free GPU with `nvidia-smi` first:

```bash
conda activate vllm
export CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=5
export HF_HUB_OFFLINE=1 VLLM_NO_USAGE_STATS=1 OMP_NUM_THREADS=4
export VLLM_USE_FLASHINFER_SAMPLER=0   # the other sampler needs CUDA headers to compile
vllm serve QuantTrio/Qwen3.6-27B-AWQ --served-model-name qwen3.6-27b-awq \
  --host 127.0.0.1 --port 8100 --max-model-len 32768 --max-num-seqs 8 \
  --gpu-memory-utilization 0.80 --enable-prefix-caching \
  --default-chat-template-kwargs '{"enable_thinking": false}'
```
