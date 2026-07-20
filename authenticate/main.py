import sys
from authentication_service import auth

def main():
    try:
        auth.authenticate()

        return 0
    except KeyboardInterrupt:
        return 0, "Service stopped by user (Ctrl+C)."
    except Exception as e:
        return 1, f"Error occurred: {e}"


if __name__ == '__main__':
    sys.exit(main())