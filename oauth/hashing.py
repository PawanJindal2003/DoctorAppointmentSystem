import bcrypt


class Hash:
    @staticmethod
    def bcrypt(password: str) -> str:
        # 1. Convert string to bytes
        pwd_bytes = password.encode('utf-8')
        # 2. Generate salt and hash
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(pwd_bytes, salt)
        # 3. Return as string for database storage
        return hashed.decode('utf-8')

    @staticmethod
    def verify(plain_password: str, hashed_password: str) -> bool:
        return bcrypt.checkpw(
            plain_password.encode('utf-8'),
            hashed_password.encode('utf-8')
        )
