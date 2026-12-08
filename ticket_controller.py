"""Couche présentation : routes HTTP du UC1 (prendre un ticket) et du UC2 (position)."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.errors import ActiveTicketExists, InvalidRequest, TicketNotFound


class TicketRequest(BaseModel):
    bureau_id: str
    service_code: str
    client_phone: str


class TicketResponse(BaseModel):
    id: int
    bureau_id: str
    service_code: str
    number: int
    position: int
    status: str


class PositionResponse(BaseModel):
    ticket_id: int
    number: int
    status: str
    position: int | None       # None si le ticket n'est plus en attente
    people_ahead: int | None


def build_router(service) -> APIRouter:
    router = APIRouter()

    @router.post("/tickets", response_model=TicketResponse, status_code=201)
    def take_ticket(request: TicketRequest):
        try:
            result = service.take_ticket(request.bureau_id, request.service_code, request.client_phone)
        except InvalidRequest as exc:
            raise HTTPException(status_code=400, detail=str(exc))
        except ActiveTicketExists:
            raise HTTPException(status_code=409, detail="Vous avez déjà un ticket en attente pour ce service.")
        t = result.ticket
        return TicketResponse(id=t.id, bureau_id=t.bureau_id, service_code=t.service_code,
                              number=t.number, position=result.position, status=t.status)

    @router.get("/tickets/{ticket_id}/position", response_model=PositionResponse)
    def get_position(ticket_id: int):
        try:
            result = service.get_position(ticket_id)
        except TicketNotFound:
            raise HTTPException(status_code=404, detail="Ticket introuvable.")
        t = result.ticket
        return PositionResponse(ticket_id=t.id, number=t.number, status=t.status,
                                position=result.position, people_ahead=result.people_ahead)

    return router