import json
import datetime

class Beacon:
    """
    Lumenova Beacon - Observability for our agent.
    Tracks every step, decision, and result.
    """
    
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.logs = []
        self.start_time = datetime.datetime.now()
    
    def log(self, agent: str, step: str, details: str, status: str = "SUCCESS"):
        entry = {
            "session_id" : self.session_id,
            "timestamp"  : datetime.datetime.now().isoformat(),
            "agent"      : agent,
            "step"       : step,
            "details"    : details,
            "status"     : status
        }
        self.logs.append(entry)
        print(f"[BEACON] [{agent}] [{step}] {details}".encode('ascii', 'ignore').decode('ascii'))
    
    def get_full_trace(self):
        return {
            "session_id"     : self.session_id,
            "total_duration" : str(datetime.datetime.now() - self.start_time),
            "total_steps"    : len(self.logs),
            "logs"           : self.logs
        }
    
    def summary(self):
        success = len([l for l in self.logs if l["status"] == "SUCCESS"])
        failed  = len([l for l in self.logs if l["status"] == "FAILED"])
        print(f"\n[BEACON SUMMARY]")
        print(f"Session     : {self.session_id}")
        print(f"Total Steps : {len(self.logs)}")
        print(f"Success     : {success}")
        print(f"Failed      : {failed}")
        print(f"Duration    : {datetime.datetime.now() - self.start_time}")