#!/usr/bin/env python3
"""Upload selected Kaggle artifacts into sequential GitHub run_NNN folders."""
from __future__ import annotations
import argparse, base64, json, os, re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote
import requests

ALLOWED_SUFFIXES={".json",".csv",".txt",".log",".md",".png",".jpg",".jpeg",".svg",".pdf"}
RUN_PATTERN=re.compile(r"^run_(\d+)$")

def github_request(session, method, url, **kwargs):
    response=session.request(method,url,timeout=60,**kwargs)
    if not response.ok:
        raise RuntimeError(f"GitHub API {method} failed ({response.status_code}): {response.text[:1000]}")
    return response.json() if response.content else {}

def next_run_id(session, owner, repo):
    url=f"https://api.github.com/repos/{owner}/{repo}/contents/experiments/kaggle_runs?per_page=1000"
    response=session.get(url,timeout=60)
    if response.status_code==404:
        return "run_001"
    if not response.ok:
        raise RuntimeError(f"Could not list existing runs ({response.status_code}): {response.text[:1000]}")
    entries=response.json()
    if not isinstance(entries,list):
        raise RuntimeError("Unexpected GitHub response while listing experiment runs.")
    ids=[]
    for item in entries:
        match=RUN_PATTERN.fullmatch(str(item.get("name","")))
        if match and item.get("type")=="dir":
            ids.append(int(match.group(1)))
    return f"run_{max(ids,default=0)+1:03d}"

def upload_file(session,owner,repo,branch,local_path,remote_path,message):
    url=f"https://api.github.com/repos/{owner}/{repo}/contents/"+quote(remote_path,safe="/")
    encoded=base64.b64encode(local_path.read_bytes()).decode("ascii")
    result=github_request(session,"PUT",url,json={"message":message,"content":encoded,"branch":branch})
    return result["content"]["path"]

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir",default="/kaggle/working/Test/kaggle_outputs")
    parser.add_argument("--owner",default="adhishmodi")
    parser.add_argument("--repo",default="Test")
    parser.add_argument("--branch",default="main")
    parser.add_argument("--run-id",default="auto",help="auto or explicit run_NNN")
    parser.add_argument("--max-mb",type=int,default=20)
    args=parser.parse_args()
    token=os.environ.get("GITHUB_TOKEN")
    if not token:
        raise SystemExit("GITHUB_TOKEN is missing. Read it from Kaggle Secrets; never hardcode it.")
    if args.max_mb<1:
        raise SystemExit("--max-mb must be at least 1.")
    source=Path(args.source_dir)
    if not source.is_dir():
        raise SystemExit(f"Output directory does not exist: {source}")
    files=sorted(p for p in source.rglob("*") if p.is_file() and p.name!="sync_manifest.json")
    if not files:
        raise SystemExit("No artifact files found; refusing to create an empty experiment run.")
    session=requests.Session()
    session.headers.update({"Accept":"application/vnd.github+json","Authorization":f"Bearer {token}",
                            "X-GitHub-Api-Version":"2022-11-28"})
    run_id=next_run_id(session,args.owner,args.repo) if args.run_id=="auto" else args.run_id
    if not RUN_PATTERN.fullmatch(run_id):
        raise SystemExit("run-id must be 'auto' or match run_NNN (e.g. run_001).")
    max_bytes=args.max_mb*1024*1024
    uploaded,skipped=[],[]
    for path in files:
        rel=path.relative_to(source)
        if path.suffix.lower() not in ALLOWED_SUFFIXES:
            skipped.append({"file":str(rel),"reason":"file type not on allowlist"}); continue
        if path.stat().st_size>max_bytes:
            skipped.append({"file":str(rel),"reason":f"larger than {args.max_mb} MB"}); continue
        if path.stat().st_size==0:
            skipped.append({"file":str(rel),"reason":"empty file"}); continue
        remote=f"experiments/kaggle_runs/{run_id}/{rel.as_posix()}"
        upload_file(session,args.owner,args.repo,args.branch,path,remote,f"Add Kaggle {run_id}: {rel.as_posix()}")
        uploaded.append(remote); print(f"Uploaded: {remote}")
    manifest={"run_id":run_id,"created_at_utc":datetime.now(timezone.utc).isoformat(),
              "source_directory":str(source),"uploaded_files":uploaded,"skipped_files":skipped,
              "note":"Curated artifacts only; datasets, raw media, weights, checkpoints and archives are excluded."}
    manifest_path=source/"sync_manifest.json"
    manifest_path.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    upload_file(session,args.owner,args.repo,args.branch,manifest_path,
                f"experiments/kaggle_runs/{run_id}/sync_manifest.json",f"Add Kaggle {run_id}: sync manifest")
    print(f"\nSync complete: {run_id}. Uploaded {len(uploaded)} artifacts plus the manifest.")
    if skipped: print(f"Skipped {len(skipped)} files; see sync_manifest.json.")

if __name__=="__main__":
    main()
