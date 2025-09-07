from pydantic import BaseModel, EmailStr, Field
from bson import ObjectId
from typing import Optional
from datetime import datetime
from pydantic.json_schema import JsonSchemaValue
from pydantic_core.core_schema import CoreSchema

class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v, *args, **kwargs):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid objectid")
        return ObjectId(v)

    # REMOVE the old __modify_schema__ method and ADD this new one.
    @classmethod
    def __get_pydantic_json_schema__(cls, core_schema: CoreSchema, handler) -> JsonSchemaValue:
        # This tells Pydantic and FastAPI to treat this field as a string in the
        # JSON Schema (which is used for the OpenAPI documentation).
        return {"type": "string"}

class User(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    name: str
    email: EmailStr
    hashed_password: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}