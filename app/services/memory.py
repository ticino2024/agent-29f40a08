"""Helpers to convert persisted conversation messages into LangChain format."""

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from app.models.conversation import ConversationMessage, MessageRole


def to_langchain_messages(messages: list[ConversationMessage]):
    """Convert ORM messages to LangChain BaseMessage objects."""
    history = []
    for message in messages:
        if message.role == MessageRole.USER:
            history.append(HumanMessage(content=message.content))
        elif message.role == MessageRole.ASSISTANT:
            history.append(AIMessage(content=message.content))
        else:
            history.append(SystemMessage(content=message.content))
    return history
