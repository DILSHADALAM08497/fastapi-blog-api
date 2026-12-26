
from pydantic import BaseModel
from pydantic import BaseModel, EmailStr, Field, ConfigDict

class BlogCreate(BaseModel):
    title: str
    content: str


#Blog response
from pydantic import BaseModel, ConfigDict

class BlogResponse(BaseModel):
    id: int
    title: str
    content: str

    model_config = ConfigDict(from_attributes=True)





# User Registration Request
class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_]+$")
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


# User Response
class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
