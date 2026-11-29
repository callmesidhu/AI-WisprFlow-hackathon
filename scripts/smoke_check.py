"""Check a key-free Compose notebook, optionally restarting its current Compose project."""
import argparse
from uuid import uuid4
import time
import subprocess
from urllib.parse import urlparse
import httpx

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url",default="http://localhost:3000")
    parser.add_argument("--restart",action="store_true",help="Restart api and mongo in the current Compose project")
    parser.add_argument("--compose-project",help="Compose project to restart when --restart is set")
    args=parser.parse_args()
    if args.restart and urlparse(args.url).hostname not in {"localhost","127.0.0.1"}:
        parser.error("Use a local Compose project for restart checks.")
    with httpx.Client(base_url=args.url,timeout=15) as client:
        page=client.get("/")
        assert page.is_success and "flutter_bootstrap.js" in page.text
        assert client.get("/flutter_bootstrap.js").is_success
        base="/api/v1"
        def post(path,body=None):
            return client.post(base+path,json=body or {}).raise_for_status().json()
        assert client.get(base+"/ready").json()["database"]=="ready"
        caps=client.get(base+"/capabilities").json()
        assert not caps["live"]
        post("/demo/session")
        state=post("/conversations",{"mode":"sample","preferred_locale":"ml-IN"})
        for text in caps["sample_turns"]["ml-IN"][:4]:
            state=post(f'/conversations/{state["_id"]}/turns',{"text":text,"revision":state["revision"],
                "source":"sample","input_locale":"ml-IN","client_turn_id":uuid4().hex,"proposal_id":(state.get("pending_action") or {}).get("id")})
        assert state["state"]=="saved"
        report=base+"/reports/"+state["result"]["record_id"]
        before=client.get(report).raise_for_status().json()
        if args.restart:
            command=["docker","compose"]
            if args.compose_project:
                command.extend(["-p",args.compose_project])
            command.extend(["restart","mongo","api"])
            subprocess.run(command,check=True)
            for _ in range(45):
                try:
                    if client.get(base+"/ready").is_success:break
                except httpx.RequestError:pass
                time.sleep(1)
        assert client.get(report).raise_for_status().json()==before
        assert len(client.get(base+"/followups").json())==1
        assert "04:30:00" in before["followup"]["due_at_utc"]
        assert "बुखार" in client.post(report+"/translate",json={"locale":"hi-IN"}).json()["text"]
        print("PASS: key-free Flutter entry, Malayalam confirmation, Hindi view and persistent reminder.")

if __name__=="__main__":
    main()
