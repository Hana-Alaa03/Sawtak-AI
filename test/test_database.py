
from src.database.models import (
    initialize_database,
    create_chat,
    get_all_chats,
    delete_chat,
    add_message,
    get_chat_messages
)


# 1. Initialize database
initialize_database()

print("\n===== CREATE CHATS =====")

ahmed_id = create_chat("Ahmed")
mom_id = create_chat("Mom")

print("Ahmed ID:", ahmed_id)
print("Mom ID:", mom_id)


# 2. Get all chats
print("\n===== ALL CHATS =====")

chats = get_all_chats()

for chat in chats:
    print(chat)


# 3. Add a text message
print("\n===== ADD TEXT MESSAGE =====")

text_message_id = add_message(
    chat_id=ahmed_id,
    message_type="text",
    content="The meeting is tomorrow at 10 AM."
)

print("Text message ID:", text_message_id)


# 4. Add a voice message
print("\n===== ADD VOICE MESSAGE =====")

voice_message_id = add_message(
    chat_id=ahmed_id,
    message_type="voice",
    audio_path="audio/example.ogg",
    raw_transcription="ميعاد الاجتماع بكرة الساعة عشرة",
    transcription="ميعاد الاجتماع بكرة الساعة عشرة"
)

print("Voice message ID:", voice_message_id)


# 5. Get messages from Ahmed
print("\n===== AHMED MESSAGES =====")

messages = get_chat_messages(ahmed_id)

for message in messages:
    print(message)


# 6. Get messages from Mom
print("\n===== MOM MESSAGES =====")

mom_messages = get_chat_messages(mom_id)

print(mom_messages)


# 7. Delete Mom chat
print("\n===== DELETE CHAT =====")

deleted = delete_chat(mom_id)

print("Mom deleted:", deleted)


# 8. Verify remaining chats
print("\n===== REMAINING CHATS =====")

for chat in get_all_chats():
    print(chat)
