from pydantic import BaseModel


class PublicationRequest(BaseModel):
    doi: str


class DOIResponse(BaseModel):
    doi: str