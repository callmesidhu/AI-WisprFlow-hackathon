from fastapi import APIRouter, Depends
from .access import worker
from .conversations import decide, new_session, process
from .graph import compile_graph
from .models import ConversationIn, Turn, Decision
from .storage import db, scoped, public
from .config import now

router = APIRouter(prefix="/conversations")
graph = compile_graph(db)

def get_session(w, identifier):
    return scoped(db.sessions,w,identifier,expires_at={"$gt":now()})

def view(s):
    return {k:v for k,v in public(s).items() if k not in {"recent_ids","last_operation"}}

@router.post("",status_code=201)
def create(req: ConversationIn,w: str = Depends(worker)):
    return view(new_session(db,w,req))

@router.get("/{identifier}")
def restore(identifier: str,w: str = Depends(worker)):
    return view(get_session(w,identifier))

@router.post("/{identifier}/turns")
def turn(identifier: str,req: Turn,w: str = Depends(worker)):
    return view(process(db,graph,get_session(w,identifier),req))

@router.post("/{identifier}/confirm")
def confirm(identifier: str,req: Decision,w: str = Depends(worker)):
    return view(decide(db,get_session(w,identifier),req.revision,req.proposal_id,True))

@router.post("/{identifier}/cancel")
def cancel(identifier: str,req: Decision,w: str = Depends(worker)):
    return view(decide(db,get_session(w,identifier),req.revision,req.proposal_id,False))
