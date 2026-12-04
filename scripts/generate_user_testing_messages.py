#!/usr/bin/env python3
"""Append a small, clearly synthetic conversation batch for UI/testing."""

import json
import random
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
USERS_FILE = ROOT / "user_testing.json"
MESSAGES_FILE = ROOT / "user_testing_messages.json"
LOCAL_TZ = timezone(timedelta(hours=8))
BATCH_SIZE = 5

TOPIC_CHAINS = [
    [
        "Aku baru membaca diskusi ini. Bagian mana dari ketentuannya yang perlu diperhatikan?",
        "Menurutku sebaiknya mulai dari syarat peserta dan periode yang tertulis.",
        "Benar, aku akan mencocokkannya lagi dengan informasi di postingan utama.",
        "Kalau ada perubahan, lebih baik kita merujuk ke pengumuman dari sumber yang sama.",
        "Setuju. Dengan begitu percakapannya tetap jelas dan tidak berdasarkan perkiraan.",
    ],
    [
        "Aku ingin memastikan urutan langkahnya sebelum melanjutkan.",
        "Coba periksa instruksi dari awal agar tidak ada bagian yang terlewat.",
        "Sudah kulihat lagi, ternyata urutannya memang perlu diikuti dengan teliti.",
        "Terima kasih, penjelasan tadi membantu memperjelas bagian tersebut.",
        "Sama-sama. Kita bisa saling mengingatkan sambil tetap mengikuti ketentuan resmi.",
    ],
    [
        "Ada yang sudah membaca pembaruan informasi hari ini?",
        "Aku baru mengeceknya. Sebaiknya kita pastikan tanggal dan batas waktunya.",
        "Aku juga akan menyimpan tautan sumbernya supaya mudah dibuka kembali.",
        "Bagus, jangan sampai kita memakai informasi yang sudah tidak berlaku.",
        "Sepakat. Kita tunggu pembaruan selanjutnya dari kanal yang sama.",
    ],
    [
        "Diskusinya membantu, terutama untuk peserta yang baru bergabung.",
        "Iya, pertanyaan dan jawaban di sini membuat alurnya lebih mudah dipahami.",
        "Kalau masih ada yang ragu, sebaiknya cek kembali ketentuan utama.",
        "Betul, komentar peserta bisa jadi bahan diskusi tetapi bukan pengganti pengumuman resmi.",
        "Terima kasih semuanya. Semoga percakapan tetap tertib dan informatif.",
    ],
]

def load_json(path):
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)

def next_message_number(messages):
    numbers = []
    for message in messages:
        match = re.fullmatch(r"MSG-(\d+)", str(message.get("id", "")))
        if match:
            numbers.append(int(match.group(1)))
    return max(numbers, default=0) + 1

def main():
    users = load_json(USERS_FILE)
    messages = load_json(MESSAGES_FILE)

    if not isinstance(users, list) or not users:
        raise ValueError("user_testing.json harus berisi array pengguna yang tidak kosong.")
    if not isinstance(messages, list):
        raise ValueError("user_testing_messages.json harus berisi array pesan.")

    user_ids = [user.get("id") for user in users]
    if any(not user_id for user_id in user_ids):
        raise ValueError("Setiap pengguna wajib memiliki id.")

    valid_user_ids = set(user_ids)
    for message in messages:
        if message.get("user_testing_id") not in valid_user_ids:
            raise ValueError(f"Referensi pengguna tidak valid pada {message.get('id')}.")

    latest = max(
        (datetime.fromisoformat(item["created_at"]) for item in messages),
        default=datetime.now(LOCAL_TZ) - timedelta(minutes=1),
    )
    now = datetime.now(LOCAL_TZ)
    first_timestamp = max(now, latest + timedelta(minutes=1))

    chain = random.choice(TOPIC_CHAINS)
    selected_users = random.sample(users, k=min(BATCH_SIZE, len(users)))
    next_number = next_message_number(messages)

    for index, (user, content) in enumerate(zip(selected_users, chain)):
        created_at = first_timestamp + timedelta(minutes=index)
        messages.append({
            "id": f"MSG-{next_number + index:03d}",
            "user_testing_id": user["id"],
            "content": content,
            "created_at": created_at.isoformat(timespec="seconds"),
        })

    messages.sort(key=lambda item: datetime.fromisoformat(item["created_at"]))

    with MESSAGES_FILE.open("w", encoding="utf-8", newline="\n") as file:
        json.dump(messages, file, ensure_ascii=False, indent=2)
        file.write("\n")

    print(f"Added {len(selected_users)} synthetic test messages; total={len(messages)}.")

if __name__ == "__main__":
    main()
