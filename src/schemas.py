from pydantic import BaseModel, Field


class Base(BaseModel):
    pass


class SUserCreate(Base):
    name: str = Field(default="", max_length=50)
    email: str = Field(nullable=False)
    balance: int = Field(default=0)


class STransactionData(Base):
    from_user_id: int = Field(me=0)
    to_user_id: int = Field(me=0)
    amount: int


class TransactionResponse(BaseModel):
    message: str
    from_user_balance: float
    to_user_balance: float
