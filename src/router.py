from fastapi import APIRouter, HTTPException, status
from .schemas import SUserCreate, STransactionData, TransactionResponse
from .database import UserCRUD
from .exceptions import TransactionError


router = APIRouter(
    prefix="",
    tags=["users-router"]
)


@router.get("/users")
async def get_all_users():
    result = await UserCRUD.get_all()
    return result 


@router.post("/user")
async def create_user(new_user: SUserCreate):
    check_email = await UserCRUD.get_by_email(email=new_user.email)
    if check_email:
        return HTTPException(
            status_code=409, 
            detail="Пользователь с таким email уже существует"
            )
    result = await UserCRUD.add(**new_user.model_dump())
    if not result:
        return HTTPException(
            status_code=500, 
            detail="Не удалось создать пользователя"
            )
    return result


@router.post("/transfer", response_model=TransactionResponse)
async def make_transfer(transaction_data: STransactionData):
    if transaction_data.from_user_id == transaction_data.to_user_id:
        return HTTPException(
            status_code=422, 
            detail="Нельзя переводить самому себе"
            )
    # transaction_res = await UserCRUD.make_transaction(transaction_data)
    try:
        to_user, from_user = await UserCRUD.make_transaction(transaction_data)
        
        return TransactionResponse(
            message="Перевод выполнен успешно",
            from_user_balance=from_user.balance,
            to_user_balance=to_user.balance
        )
        
    except TransactionError:
        raise
    except Exception as e:
        print(e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Неизвестная ошибка при выполнении транзакции"
        )
