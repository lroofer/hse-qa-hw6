from __future__ import annotations

import base64
import struct
from typing import ClassVar

# Java ObjectOutputStream class descriptors for the two numeric payload types.
_NUMBER_DESCRIPTOR = (
    "787200106a6176612e6c616e672e4e756d62657286ac951d0b94e08b0200007870"
)
_LONG_HEADER = bytes.fromhex(
    "aced00057372000e6a6176612e6c616e672e4c6f6e67"
    "3b8be490cc8f23df0200014a000576616c7565" + _NUMBER_DESCRIPTOR
)
_DOUBLE_HEADER = bytes.fromhex(
    "aced0005737200106a6176612e6c616e672e446f75626c65"
    "80b3c24a296bfb0402000144000576616c7565" + _NUMBER_DESCRIPTOR
)


class OperationResponse:
    SUCCEED = 0
    ALREADY_LOGGED = 1
    NOT_LOGGED = 2
    NO_USER_INCORRECT_PASSWORD = 3
    INCORRECT_RESPONSE = 4
    UNDEFINED_ERROR = 5
    INCORRECT_SESSION = 6
    NO_MONEY = 7
    ENCODING_ERROR = 8
    ALREADY_INITIATED = 9
    NULL_ARGUMENT = 10
    CONNECTION_ERROR = 11

    ACCOUNT_MANAGER_RESPONSE: ClassVar[OperationResponse]
    NO_USER_INCORRECT_PASSWORD_RESPONSE: ClassVar[OperationResponse]
    UNDEFINED_ERROR_RESPONSE: ClassVar[OperationResponse]
    NOT_LOGGED_RESPONSE: ClassVar[OperationResponse]
    INCORRECT_SESSION_RESPONSE: ClassVar[OperationResponse]
    SUCCEED_RESPONSE: ClassVar[OperationResponse]
    NO_MONEY_RESPONSE: ClassVar[OperationResponse]
    ENCODING_ERROR_RESPONSE: ClassVar[OperationResponse]
    ALREADY_INITIATED_RESPONSE: ClassVar[OperationResponse]
    NULL_ARGUMENT_EXCEPTION: ClassVar[OperationResponse]
    CONNECTION_ERROR_RESPONSE: ClassVar[OperationResponse]

    def __init__(self, code: int, body: object = None):
        self.code = code
        self.body = body

    def to_result_string(self) -> str:
        if self.body is None:
            return str(self.code)
        if isinstance(self.body, str):
            return f"{self.code}|1|{self.body}"
        if isinstance(self.body, OperationResponse):
            return f"{self.code}|3|{self.body.to_result_string()}"
        if type(self.body) is int:
            raw = _LONG_HEADER + struct.pack(">q", self.body)
        elif isinstance(self.body, float):
            raw = _DOUBLE_HEADER + struct.pack(">d", self.body)
        else:
            raise TypeError("Unsupported response body")
        return f"{self.code}|2|{base64.b64encode(raw).decode('ascii')}"

    @staticmethod
    def _decode_number(payload: str) -> int | float:
        raw = base64.b64decode(payload, validate=True)
        header, value = raw[:-8], raw[-8:]
        if header == _LONG_HEADER:
            return int.from_bytes(value, "big", signed=True)
        if header == _DOUBLE_HEADER:
            return struct.unpack(">d", value)[0]
        raise ValueError("Unsupported Java number")

    @classmethod
    def from_string(cls, string: str) -> OperationResponse:
        head, separator, tail = string.partition("|")
        try:
            code = int(head)
        except ValueError:
            return cls(cls.UNDEFINED_ERROR, string)
        if not separator:
            return cls(code) if code >= 0 else cls(cls.UNDEFINED_ERROR, string)
        mode, delimiter, payload = tail.partition("|")
        if not delimiter:
            return cls(cls.UNDEFINED_ERROR, tail)
        try:
            return cls(code, cls._decode_body(mode, payload))
        except ValueError:
            return cls(cls.UNDEFINED_ERROR, tail)

    @classmethod
    def _decode_body(cls, mode: str, payload: str) -> object:
        if mode == "1":
            return payload
        if mode == "2":
            return cls._decode_number(payload)
        if mode == "3":
            return cls.from_string(payload)
        raise ValueError("Unknown response mode")

    @classmethod
    def code_to_error_message(cls, code: int) -> str:
        messages = {
            cls.SUCCEED: "SUCCEED",
            cls.ALREADY_LOGGED: "ALREADY LOGGED OR REGISTERED",
            cls.NOT_LOGGED: "NOT LOGGED",
            cls.NO_USER_INCORRECT_PASSWORD: "INCORRECT PASSWORD OR NO SUCH USER",
            cls.INCORRECT_RESPONSE: "INCORRECT RESPONCE",
            cls.UNDEFINED_ERROR: "UNDEFINED ERROR",
            cls.INCORRECT_SESSION: "INCORRECT SESSION NUMBER",
            cls.NO_MONEY: "NOT ENOUGH MONEYS ON BALANCE",
            cls.ENCODING_ERROR: "ENCODING CANNOT BE MADE",
            cls.ALREADY_INITIATED: "ACCOUNT WAS ALREADY INITIATED",
            cls.NULL_ARGUMENT: "Null argument is prohibited",
            cls.CONNECTION_ERROR: "No connection to server",
        }
        return messages.get(code, f"CODE_{code}")

    def __str__(self) -> str:
        message = self.code_to_error_message(self.code)
        return message if self.body is None else f"{message}[{self.body}]"


OperationResponse.ACCOUNT_MANAGER_RESPONSE = OperationResponse(
    OperationResponse.ALREADY_LOGGED
)
OperationResponse.NO_USER_INCORRECT_PASSWORD_RESPONSE = OperationResponse(
    OperationResponse.NO_USER_INCORRECT_PASSWORD
)
OperationResponse.UNDEFINED_ERROR_RESPONSE = OperationResponse(
    OperationResponse.UNDEFINED_ERROR
)
OperationResponse.NOT_LOGGED_RESPONSE = OperationResponse(OperationResponse.NOT_LOGGED)
OperationResponse.INCORRECT_SESSION_RESPONSE = OperationResponse(
    OperationResponse.INCORRECT_SESSION
)
OperationResponse.SUCCEED_RESPONSE = OperationResponse(OperationResponse.SUCCEED)
OperationResponse.NO_MONEY_RESPONSE = OperationResponse(OperationResponse.NO_MONEY)
OperationResponse.ENCODING_ERROR_RESPONSE = OperationResponse(
    OperationResponse.ENCODING_ERROR
)
OperationResponse.ALREADY_INITIATED_RESPONSE = OperationResponse(
    OperationResponse.ALREADY_INITIATED
)
OperationResponse.NULL_ARGUMENT_EXCEPTION = OperationResponse(
    OperationResponse.NULL_ARGUMENT
)
OperationResponse.CONNECTION_ERROR_RESPONSE = OperationResponse(
    OperationResponse.CONNECTION_ERROR
)
