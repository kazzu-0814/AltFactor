from __future__ import annotations
import hashlib, json, shutil, time
from pathlib import Path
from .cancellation import OperationCancelledError, throw_if_cancelled
from .errors import AttError
from .progress import emit

MODEL_REPOS={"tiny":"Systran/faster-whisper-tiny","base":"Systran/faster-whisper-base","small":"Systran/faster-whisper-small","medium":"Systran/faster-whisper-medium","large-v3":"Systran/faster-whisper-large-v3"}
REQUIRED=("config.json","model.bin","tokenizer.json")

def model_path(root: Path, model: str) -> Path: return root / model
def validate(root: Path, model: str, cancel_file: Path | None = None, load: bool = True) -> dict[str, object]:
    throw_if_cancelled(cancel_file); target=model_path(root,model)
    missing=[name for name in REQUIRED if not (target/name).is_file() or (target/name).stat().st_size==0]
    marker=target/".incomplete"
    if missing: return {"valid":False,"state":"incomplete","missing":missing,"path":str(target)}
    if marker.exists() and not load: return {"valid":False,"state":"incomplete","missing":missing,"path":str(target)}
    if load:
        try:
            from faster_whisper import WhisperModel
            WhisperModel(str(target),device="cpu",compute_type="int8")
        except Exception as error: return {"valid":False,"state":"corrupted","error":str(error),"path":str(target)}
    marker.unlink(missing_ok=True)
    return {"valid":True,"state":"installed","size_bytes":sum(p.stat().st_size for p in target.rglob("*") if p.is_file()),"path":str(target)}

def check_file(path: Path, spec: dict) -> bool:
    if not path.is_file() or path.stat().st_size != spec["size"]:
        return False
    if spec.get("lfs"):
        with path.open("rb") as stream:
            return hashlib.file_digest(stream, "sha256").hexdigest() == spec["lfs"]["sha256"]
    data = path.read_bytes()
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest() == spec["blobId"]

def download(root: Path, model: str, cancel_file: Path | None = None) -> None:
    if model not in MODEL_REPOS: raise AttError("ATT_MODEL_VALIDATION_FAILED","不正なモデルIDです")
    root.mkdir(parents=True,exist_ok=True); target=model_path(root,model); marker=target/".incomplete"; target.mkdir(parents=True,exist_ok=True);marker.write_text("downloading",encoding="utf-8")
    try:
        from huggingface_hub import hf_hub_download
        info=json.loads(Path(__file__).with_name("models.json").read_text("utf8"))[model]
        total=sum(f["size"] for f in info["files"])
        done=0
        for spec in sorted(info["files"], key=lambda f:f["size"]):
            throw_if_cancelled(cancel_file)
            name=spec["rfilename"]
            path=target/name
            emit("model_download_progress",model=model,value=int(done*100/total),message=name,stage="download")
            if not check_file(path,spec):
                for attempt in range(3):
                    throw_if_cancelled(cancel_file)
                    try:
                        hf_hub_download(repo_id=MODEL_REPOS[model],filename=name,revision=info["revision"],
                                        local_dir=target,force_download=path.exists())
                        if not check_file(path,spec):
                            raise ValueError("Integrity error: "+name)
                        break
                    except OperationCancelledError:
                        raise
                    except Exception:
                        if attempt == 2: raise
                        time.sleep(2 ** attempt)
            done+=spec["size"]
        throw_if_cancelled(cancel_file)
        result=validate(root,model,cancel_file,load=True)
        if not result["valid"]: raise AttError("ATT_MODEL_VALIDATION_FAILED",json.dumps(result,ensure_ascii=False))
        emit("model_download_progress",model=model,value=100,message="ダウンロードと検証が完了しました",stage="completed")
    except OperationCancelledError: raise
    except Exception as error: raise AttError("ATT_MODEL_DOWNLOAD_INCOMPLETE",f"モデル取得に失敗しました: {error}") from error

def safe_delete(root: Path, model: str) -> None:
    if model not in MODEL_REPOS: raise AttError("ATT_MODEL_DELETE_FAILED","不正なモデルIDです")
    target=model_path(root,model); resolved_root=root.resolve(); resolved=target.resolve()
    if resolved.parent != resolved_root or target.is_symlink(): raise AttError("ATT_MODEL_DELETE_FAILED","安全でない削除パスです")
    if target.exists(): shutil.rmtree(target)
