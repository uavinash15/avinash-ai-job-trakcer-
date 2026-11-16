import os

def main():
    log_path = "C:\\Users\\Admin\\.gemini\\antigravity\\brain\\ce975592-a1da-42bb-80dc-3e4623d6b564\\.system_generated\\tasks\\task-635.log"
    if os.path.exists(log_path):
        print("Log file exists!")
        with open(log_path, "r", encoding="utf-8") as f:
            print(f.read())
    else:
        print("Log file does not exist yet.")

if __name__ == "__main__":
    main()
