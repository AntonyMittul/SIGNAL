from pydantic import BaseModel, Field


class Credentials(BaseModel):
    email: str = Field(min_length=5, max_length=320)
    password: str = Field(min_length=8, max_length=128)


class GoogleCredential(BaseModel):
    credential: str


class AuthResponse(BaseModel):
    token: str
    user: dict[str, str]
