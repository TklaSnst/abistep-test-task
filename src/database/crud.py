from sqlalchemy import select, update, delete
from sqlalchemy.exc import SQLAlchemyError
from src.database.database import async_session_maker
from src.database.models import User
from src.schemas import STransactionData
from src.exceptions import ( 
    TransactionError, SenderNotFoundError, RecipientNotFoundError,
    InsufficientFundsError, DatabaseTransactionError                        
)


class BaseCRUD:
    model = None

    @classmethod
    async def get_all(cls):
        async with async_session_maker() as session:
            query = select(cls.model)
            products = await session.execute(query)
            return products.scalars().all()

    @classmethod
    async def add(cls, **values):
        async with async_session_maker() as session:
            async with session.begin():
                new_instance = cls.model(**values)
                session.add(new_instance)
                try:
                    await session.commit()
                except SQLAlchemyError as e:
                    await session.rollback()
                    return None
                return new_instance
            

class UserCRUD(BaseCRUD):
    model = User

    async def get_by_email(email: str) -> User | None:
        async with async_session_maker() as session:
            stmt = select(User).where(User.email == email)
            result = await session.execute(stmt)
            return result.scalar()


    async def make_transaction(transaction_data: STransactionData):
        async with async_session_maker() as session:
            stmt = select(User).where(User.id == transaction_data.from_user_id)
            res = await session.execute(stmt)
            from_user = res.scalar()
            if not from_user:
                raise SenderNotFoundError("Отправитель не найден")
            if from_user.balance < transaction_data.amount:
                raise InsufficientFundsError("На балансе отправителя недостаточно средств")
            stmt = select(User).where(User.id == transaction_data.to_user_id)
            res = await session.execute(stmt)
            to_user = res.scalar()
            if not from_user:
                raise RecipientNotFoundError("Получатель не найден")
            to_user.balance = to_user.balance + transaction_data.amount
            from_user.balance = from_user.balance - transaction_data.amount
            try:
                await session.commit()
            except (SenderNotFoundError, InsufficientFundsError, RecipientNotFoundError) as e:
                await session.rollback()
                raise e
            except Exception as e:
                await session.rollback()
                raise DatabaseTransactionError(f"Ошибка при переводе: {str(e)}")
            return [to_user, from_user]
