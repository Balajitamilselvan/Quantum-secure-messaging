# web/rooms.py

from typing import Dict, List, Optional
from detection.decision_engine import AdaptiveDecisionEngine, SecurityStatus

class Room:
    def __init__(self, room_id: str, session_key: bytes, initial_qber: float):
        self.room_id = room_id
        self.session_key = session_key
        
        # Security State
        self.decision_engine = AdaptiveDecisionEngine()
        self.initial_decision = self.decision_engine.evaluate(initial_qber)
        self.current_status = self.initial_decision.status
        self.qber_history = [initial_qber]
        
        self.clients = []

    def update_security(self, new_qber: float) -> SecurityStatus:
        decision = self.decision_engine.evaluate(new_qber)
        self.current_status = decision.status
        self.qber_history.append(new_qber)
        return self.current_status

    def is_secure(self) -> bool:
        return self.current_status == SecurityStatus.SAFE

# Global in-memory storage
rooms: Dict[str, Room] = {}

def create_room(room_id, session_key, qber) -> Room:
    new_room = Room(room_id, session_key, qber)
    rooms[room_id] = new_room
    return new_room

def get_room(room_id) -> Optional[Room]:
    return rooms.get(room_id)
