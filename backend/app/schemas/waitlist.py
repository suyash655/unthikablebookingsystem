from pydantic import BaseModel
from typing import List, Optional
from uuid import UUID
from datetime import datetime
from app.models.enums import WaitlistEntryStatus, WaitlistOfferStatus

class WaitlistJoinRequest(BaseModel):
    show_id: UUID
    category_id: UUID

class WaitlistEntryRead(BaseModel):
    id: UUID
    show_id: UUID
    category_id: UUID
    status: WaitlistEntryStatus
    position: int
    joined_at: datetime

class WaitlistOfferRead(BaseModel):
    id: UUID
    show_seat_id: UUID
    seat_label: str
    expires_at: datetime
    status: WaitlistOfferStatus

class WaitlistDashboard(BaseModel):
    entries: List[WaitlistEntryRead]
    offers: List[WaitlistOfferRead]
    
class WaitlistOfferAccept(BaseModel):
    token: Optional[str] = None
