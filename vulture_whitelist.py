from unittest.mock import Mock

from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse
from ru.hse.client.Client import Client

# Public methods available to applications using the client.
Client.get_account_manager
IAuthorizationSource.ping

# Named responses exposed by the original client API.
OperationResponse.ACCOUNT_MANAGER_RESPONSE
OperationResponse.NO_USER_INCORRECT_PASSWORD_RESPONSE
OperationResponse.UNDEFINED_ERROR_RESPONSE
OperationResponse.INCORRECT_SESSION_RESPONSE
OperationResponse.SUCCEED_RESPONSE
OperationResponse.NO_MONEY_RESPONSE
OperationResponse.ENCODING_ERROR_RESPONSE

# These descriptors are read by unittest.mock when the mock is called.
Mock.return_value
Mock.side_effect
