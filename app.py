import sqlite3
import json

conn = sqlite3.connect("posts.db", isolation_level=None)
conn.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, data TEXT NOT NULL)")

def create_user(username, posts):
    data = {"username": username, "posts": posts}
    conn.execute("INSERT INTO users (data) VALUES (?)", (json.dumps(data),))
    return True

def get_all_usernames():
    rows = conn.execute("SELECT json_extract(data, '$.username') FROM users").fetchall()
    return [row[0] for row in rows]

def get_posts_for_user(username):
    row = conn.execute("SELECT json_extract(data, '$.posts') FROM users WHERE json_extract(data, '$.username') = ?", (username,)).fetchone()
    return json.loads(row[0]) if row else []

def save_posts(username, posts):
    data = {"username": username, "posts": posts}
    conn.execute("UPDATE users SET data = ? WHERE json_extract(data, '$.username') = ?", (json.dumps(data), username))

def add_post_for_user(username, post):
    posts = get_posts_for_user(username)
    posts.append(post)
    save_posts(username, posts)
    return True

def delete_user(username):
    conn.execute("DELETE FROM users WHERE json_extract(data, '$.username') = ?", (username,))
    return True

def delete_post_from_user(username, post_index):
    posts = get_posts_for_user(username)
    if post_index < 0 or post_index >= len(posts):
        return False
    posts.pop(post_index)
    save_posts(username, posts)
    return True

def search_posts_by_keyword(keyword):
    results = []
    for row in conn.execute("SELECT data FROM users").fetchall():
        user = json.loads(row[0])
        for post in user["posts"]:
            if keyword in post:
                results.append(user)
                break
    return results

def main():
    while True:
        print("\n1. Create user\n2. List all usernames\n3. Get posts for a user\n4. Add post for a user")
        print("5. Delete user\n6. Delete specific post for a user\n7. Search posts by keyword\n8. Exit")
        choice = input("Enter your choice: ")
        if choice == "1":
            username = input("Enter username: ")
            posts = [p.strip() for p in input("Enter posts (comma-separated): ").split(",")]
            create_user(username, posts)
            print("User created")
        elif choice == "2":
            print(get_all_usernames())
        elif choice == "3":
            print(get_posts_for_user(input("Enter username: ")))
        elif choice == "4":
            add_post_for_user(input("Enter username: "), input("Enter post: "))
            print("Post added")
        elif choice == "5":
            delete_user(input("Enter username: "))
            print("User deleted")
        elif choice == "6":
            username = input("Enter username: ")
            index = int(input("Enter post index (0 = first post): "))
            if delete_post_from_user(username, index):
                print("Post deleted")
            else:
                print("Error deleting post")
        elif choice == "7":
            print(search_posts_by_keyword(input("Enter keyword: ")))
        elif choice == "8":
            break
        else:
            print("Invalid choice")
    conn.close()

main()