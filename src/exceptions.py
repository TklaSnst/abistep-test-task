class TransactionError(Exception):
    """Базовое исключение для ошибок транзакций"""
    pass

class SenderNotFoundError(TransactionError):
    pass

class InsufficientFundsError(TransactionError):
    pass

class RecipientNotFoundError(TransactionError):
    pass

class DatabaseTransactionError(TransactionError):
    pass

