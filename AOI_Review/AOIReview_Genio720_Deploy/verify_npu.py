#!/usr/bin/env python3
"""Board-side self-check for the AOI Review NPU deployment.

Registers the NeuroPilot execution provider, creates a session, and runs one
forward pass. Exits non-zero if the provider cannot be registered.

Usage:
    python3 verify_npu.py [--model PATH] [--ep-lib PATH]
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import onnxruntime as ort

BASE = Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model",
                    default=str(BASE.parent / "AOIReview_WebDemo" / "aoi_review_resnet18_mobiwire_v4.onnx"))
    ap.add_argument("--ep-lib", default=str(BASE / "lib" / "libonnxruntime_providers_neuropilot.so"))
    args = ap.parse_args()

    model_path = Path(args.model)
    ep_lib = Path(args.ep_lib)

    print(f"onnxruntime {ort.__version__}")
    print(f"model       {model_path}")
    print(f"ep library  {ep_lib}")

    if not model_path.exists():
        print(f"FAIL: model not found at {model_path}")
        return 1
    if not ep_lib.exists():
        print(f"FAIL: EP library not found at {ep_lib}")
        return 1
    import onnx
    ext = [e.value for t in onnx.load(str(model_path), load_external_data=False).graph.initializer
           for e in t.external_data if e.key == "location"]
    if ext:
        for companion in sorted(set(ext)):
            c = model_path.parent / companion
            print(f"            external {companion}: {'present' if c.exists() else 'MISSING'}")
    else:
        print("            external data: none (single-file model)")

    try:
        ort.register_execution_provider_library("NeuroPilot", str(ep_lib))
    except Exception as e:
        print(f"FAIL: EP registration failed: {e}")
        print("      Check that the Neuron runtime is installed on this board.")
        return 1

    so = ort.SessionOptions()
    so.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    try:
        sess = ort.InferenceSession(str(model_path), so, providers=["NeuroPilot", "CPUExecutionProvider"])
    except Exception as e:
        print(f"FAIL: session creation failed: {e}")
        return 1

    providers = sess.get_providers()
    inp = sess.get_inputs()[0]
    out = sess.get_outputs()[0]
    print(f"providers   {providers}")
    print(f"input       {inp.name} {inp.shape} {inp.type}")
    print(f"output      {out.name} {out.shape} {out.type}")

    shape = [d if isinstance(d, int) and d > 0 else 1 for d in inp.shape]
    x = np.random.rand(*shape).astype(np.float32)
    try:
        y = sess.run([out.name], {inp.name: x})[0]
    except Exception as e:
        print(f"FAIL: inference failed: {e}")
        return 1

    print(f"inference   ok, output shape {y.shape}")
    if "NeuroPilot" in providers:
        print("RESULT: NPU active")
        return 0
    print("RESULT: EP registered but not used, running on CPU")
    return 2


if __name__ == "__main__":
    sys.exit(main())
