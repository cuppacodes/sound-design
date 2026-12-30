"""Run in the optional isolated model environment. Only accept text and generation settings."""

import json
import os
import sys
from pathlib import Path
from unittest.mock import patch


def load_pipeline(weights, torch, pipeline):
    """Keep the pinned model's large temporary FP32 transformer off host RAM."""
    from contextlib import nullcontext

    allocation = nullcontext()
    if torch.cuda.mem_get_info()[0] >= 24 * 1024**3:
        from moss_soundeffect_v2.diffsynth.pipelines import wan_audio

        model = wan_audio.WanAudioModel

        def gpu_model(*args, **kwargs):
            with torch.device("cuda"):
                return model(*args, **kwargs)

        # Scope the change to construction inside this isolated worker. The
        # upstream loader still reads and applies the same verified weights.
        allocation = patch.object(wan_audio, "WanAudioModel", gpu_model)
    with allocation:
        return pipeline.from_pretrained(str(weights), torch_dtype=torch.bfloat16, device="cuda")


def generate(weights, requests, out):
    # Eager execution also works on Windows without a Triton toolchain.
    os.environ.update(
        HF_HUB_OFFLINE="1",
        TRANSFORMERS_OFFLINE="1",
        HF_HUB_DISABLE_TELEMETRY="1",
        TORCH_FORCE_WEIGHTS_ONLY_LOAD="1",
        TORCH_COMPILE_DISABLE="1",
        TORCHDYNAMO_DISABLE="1",
    )
    if not (weights / "model_index.json").is_file():
        raise FileNotFoundError("Install the local MOSS weights first")
    import numpy as np
    import torch
    from moss_soundeffect_v2 import MossSoundEffectPipeline

    if not torch.cuda.is_available() or not torch.cuda.is_bf16_supported():
        raise RuntimeError("The V6 neural backend needs a BF16-capable CUDA GPU")
    torch.set_num_threads(4)
    pipe = load_pipeline(weights, torch, MossSoundEffectPipeline)
    if pipe.sample_rate != 48000:
        raise ValueError("Expected 48 kHz model")
    with torch.inference_mode():
        for i, job in enumerate(requests):
            print(f"Generating {i + 1}/{len(requests)}", flush=True)
            samples = pipe(
                prompt=job["prompt"],
                seconds=job["seconds"],
                seed=job["seed"],
                num_inference_steps=job["steps"],
                cfg_scale=job["guidance"],
                sigma_shift=5.0,
                progress_bar_cmd=lambda x: x,
            )
            x = samples[0, 0].float().cpu().numpy()
            # Upstream truncates float seconds, e.g. 2.3 s can lose its final sample.
            n = round(48000 * job["seconds"])
            if len(x) == n - 1 and int(48000 * job["seconds"]) == n - 1:
                x = np.pad(x, (0, 1), mode="edge")
            if len(x) != n or not np.isfinite(x).all():
                raise ValueError("Unexpected neural output length or value")
            with (out / f"{i}.npy").open("xb") as f:
                np.save(f, x, allow_pickle=False)


if __name__ == "__main__":
    generate(
        Path(sys.argv[1]), json.loads(sys.stdin.buffer.read().decode("utf8")), Path(sys.argv[2])
    )
