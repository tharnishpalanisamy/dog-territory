from uuid import UUID

from app.clients import AIServiceClient
from app.core.config import setting
from app.repositories.implementation import ConversationRepository, MessageRepository
from app.schemas import ChatHistoryMessage, ChatRequest


class ChatService:
    def __init__(
        self,
        ai_client: AIServiceClient,
        message_repository: MessageRepository,
        conversation_repository: ConversationRepository,
    ):
        self.ai_client = ai_client
        self.message_repository = message_repository
        self.conversation_repository = conversation_repository

    async def chat(self, chat_request: ChatRequest, conversation_id: UUID | None = None):
        if conversation_id is not None:
            messages = await self.message_repository.get_by_conversation_id(
                conversation_id=conversation_id,
                filters={
                    "limit": setting.CHAT_HISTORY_LIMIT,
                    "skip": 0,
                    "order": "desc",
                },
            )
            # Query newest first to enforce the history limit, then send the
            # selected messages to the AI in chronological order.
            chat_request.history = [
                ChatHistoryMessage(role=message.role, content=message.content)
                for message in reversed(messages)
            ]
        response = await self.ai_client.chat(chat_request)
        return response
