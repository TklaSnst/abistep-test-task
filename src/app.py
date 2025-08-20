from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from .router import router as users_router
from contextlib import asynccontextmanager
from .database import create_tables
from .exceptions import ( 
    TransactionError, SenderNotFoundError, RecipientNotFoundError,
    InsufficientFundsError, DatabaseTransactionError                        
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_tables()
    yield


app = FastAPI(title="transactions", lifespan=lifespan)
app.include_router(users_router)

@app.exception_handler(SenderNotFoundError)
async def sender_not_found_handler(request: Request, exc: SenderNotFoundError):
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": str(exc), "error_code": "SENDER_NOT_FOUND"}
    )

@app.exception_handler(InsufficientFundsError)
async def insufficient_funds_handler(request: Request, exc: InsufficientFundsError):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": str(exc), "error_code": "INSUFFICIENT_FUNDS"}
    )

@app.exception_handler(RecipientNotFoundError)
async def recipient_not_found_handler(request: Request, exc: RecipientNotFoundError):
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": str(exc), "error_code": "RECIPIENT_NOT_FOUND"}
    )

@app.exception_handler(DatabaseTransactionError)
async def database_transaction_handler(request: Request, exc: DatabaseTransactionError):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Внутренняя ошибка сервера", "error_code": "DATABASE_ERROR"}
    )
