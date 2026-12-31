"""Isolated CTranslate2 trials. No inference imports on the UI/idle path."""
import ctypes as c
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time

PINS = {
    "cudart64_12.dll": "5F2A688809EFAE39EAD358EBB7F3CA4D4E1EEE4641035BAB5C4BE1E8F449BBC3",
    "cublasLt64_12.dll": "4885CE8E42B219C22607E5131693D76EE8AFDD8AC5B5A101301440E9835E0262",
    "cublas64_12.dll": "B7598A5DB3702350A79E685FA2B54AB86E302E6E116985CCF8DC5599CDEBDC7E",
}
_loaded = []


def prepare():
    if os.name != "nt" or _loaded:
        return
    for directory in (Path(__file__).resolve().parents[2]/"accelerators/cuda12",
                      Path(os.environ["LOCALAPPDATA"])/"Programs/Ollama/lib/ollama/cuda_v12"):
        if not directory.is_absolute():
            continue
        try:
            for name, digest in PINS.items():
                with (directory/name).open("rb") as f:
                    if hashlib.file_digest(f, "sha256").hexdigest().upper() != digest:
                        raise ValueError(name)
            _loaded.extend([c.WinDLL(str(directory/name), winmode=0x900) for name in PINS])
            return
        except (OSError, ValueError):
            continue


def inventory():
    result = dict(cpu=platform.machine(), gpu=[], npu=[], cuda=[])
    if os.name != "nt":
        return result
    try:
        # DXGI_ADAPTER_DESC1, native pointer width.
        class Desc(c.Structure):
            _fields_ = [("name", c.c_wchar*128), ("vendor", c.c_uint),
                        ("ids", c.c_uint*3), ("dedicated", c.c_size_t),
                        ("system", c.c_size_t), ("shared", c.c_size_t),
                        ("luid", c.c_uint*2), ("flags", c.c_uint)]
        ptr = c.c_void_p
        def method(obj, slot, *args):
            addr = c.cast(obj, c.POINTER(c.POINTER(ptr)))[0][slot]
            return c.WINFUNCTYPE(c.c_long, ptr, *args)(addr)
        import uuid
        factory = ptr()
        dxgi = c.WinDLL("dxgi.dll", winmode=0x800)
        iid = uuid.UUID("770aae78-f26f-4dba-a829-253c83d1b387").bytes_le
        if dxgi.CreateDXGIFactory1(iid, c.byref(factory)) == 0:
            try:
                for i in range(64):
                    a = ptr()
                    if method(factory,12,c.c_uint,ptr)(factory,i,c.byref(a)):
                        break
                    try:
                        d = Desc()
                        if not method(a,10,ptr)(a,c.byref(d)) and not d.flags & 2:
                            version = c.c_uint64()
                            hr = method(a,9,ptr,ptr)(a,uuid.UUID("54ec77fa-1377-44e6-8c32-88fd5f44c84c").bytes_le,c.byref(version))
                            driver_version = None if hr else ".".join(str((version.value>>n)&65535) for n in (48,32,16,0))
                            result["gpu"].append(dict(name=d.name,vendor=hex(d.vendor),
                                dedicated=d.dedicated,shared=d.shared,driver=driver_version,luid=list(d.luid)))
                    finally:
                        method(a,2)(a)
            finally:
                method(factory,2)(factory)
        driver = c.WinDLL("nvcuda.dll", winmode=0x800)
        count = c.c_int()
        if driver.cuInit(0) or driver.cuDeviceGetCount(c.byref(count)):
            return result
        for index in range(count.value):
            name = c.create_string_buffer(256)
            major, minor = c.c_int(), c.c_int()
            driver.cuDeviceGetName(name,256,index)
            driver.cuDeviceComputeCapability(c.byref(major),c.byref(minor),index)
            result["cuda"].append(dict(index=index,name=name.value.decode(),
                architecture=f"SM {major.value}.{minor.value}"))
    except (OSError, AttributeError) as e:
        result["error"] = str(e)
    return result


def trial(model, device, index, precision):
    if device == "cuda":
        prepare()
    import ctranslate2 as ct
    import numpy as np
    from faster_whisper import WhisperModel
    supported = sorted(ct.get_supported_compute_types(device,index))
    if precision not in supported:
        raise ValueError(f"{precision} 非対応")
    def free():
        size, total = c.c_size_t(), c.c_size_t()
        if device == "cuda" and _loaded:
            lib = _loaded[0]
            if not lib.cudaSetDevice(index) and not lib.cudaMemGetInfo(c.byref(size),c.byref(total)):
                return size.value
    before = free()
    if before and before < (Path(model)/"model.bin").stat().st_size + 512*1024**2:
        raise MemoryError("空きVRAM不足")
    w = WhisperModel(model, device=device, device_index=index, compute_type=precision,
                     cpu_threads=2, local_files_only=True)
    times = []
    for _ in range(2):
        start = time.perf_counter()
        list(w.transcribe(np.zeros(32000,dtype=np.float32),language="ja",beam_size=1)[0])
        times.append(time.perf_counter()-start)
    after = free()
    return dict(device=device,index=index,precision=precision,times=times,
                free_before=before,free_after=after,supported=supported,ct=ct.__version__)


def probe(*args):
    try:
        p = subprocess.run([sys.executable,str(Path(__file__).resolve()),*map(str,args)],
                           capture_output=True,timeout=75,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        if p.returncode:
            return {"error": f"終了 {p.returncode}"}
        return json.loads(p.stdout)
    except (OSError,ValueError,subprocess.TimeoutExpired) as e:
        return {"error":type(e).__name__}


def score(row):
    free = row["free_after"]
    return row["times"][-1] * (2 if free is not None and free < 384*1024**2 else 1)


_choices = {}

def select(model, requested="auto", index=-1, mode="standard", report=print):
    if requested == "cpu":
        return "cpu","int8",0
    binary = Path(model)/"model.bin"
    if not binary.is_file():
        return "cpu","int8",0
    key = (str(binary.resolve()),binary.stat().st_mtime_ns,requested,index,mode)
    if key in _choices:
        expires, choice = _choices[key]
        if time.monotonic() < expires:
            report(f"実測キャッシュ {choice[0]} {choice[1]}")
            return choice
    rows = []
    devices = probe().get("cuda",[])
    if not devices:
        report("CUDA デバイス未検出")
    for gpu in devices:
        if index >= 0 and index != gpu["index"]:
            continue
        for precision in ("float16","int8_float16"):
            row = probe(model,"cuda",gpu["index"],precision)
            report(f'{gpu["name"]} {precision} {row}')
            if "error" not in row and (mode != "quality" or precision == "float16"):
                rows.append(row)
    if requested == "auto" and rows:
        cpu = probe(model,"cpu",0,"int8")
        report(f"CPU {cpu}")
        if "error" not in cpu:
            rows.append(cpu)
    if not rows:
        report("CUDA 初期化不可 → CPU int8")
        return "cpu","int8",0
    best = min(rows,key=score)
    if best["device"] == "cuda":
        prepare()
    report(f'実測選択 {best["device"]} {best["precision"]}')
    choice = best["device"],best["precision"],best["index"]
    _choices.clear()
    _choices[key] = time.monotonic()+300,choice
    return choice


if __name__ == "__main__":
    try:
        args = sys.argv[1:]
        print(json.dumps(inventory() if not args else trial(args[0],args[1],int(args[2]),args[3])))
    except Exception as e:
        print(json.dumps({"error":str(e)[:300]}))

