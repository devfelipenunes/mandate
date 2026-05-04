from mandate_sdk import MandateClient, MandatePermission


def main() -> None:
    # This will load configuration from .env file
    # Ensure MANDATE_SIGNER_SECRET is set
    try:
        client = MandateClient.from_env()
    except Exception as e:
        print(f"Error initializing client: {e}")
        return

    print("Issuing a new agent mandate...")
    
    # You can now use a list of strings for permissions!
    permissions = ["READ", "WRITE", "FINANCIAL"]
    
    result = client.issue_agent(
        permissions=permissions,
        duration_seconds=3600,
    )

    print("-" * 30)
    print("Agent public key:", result.agent_public_key)
    print("Agent secret key:", result.agent_secret)
    print("Tx status:", result.tx.status)
    print("Tx hash:", result.tx.hash)
    print("-" * 30)
    
    # Verify the status
    print("Checking agent status...")
    status = client.get_agent_auth(result.agent_public_key)
    print("On-chain data:", status)


if __name__ == "__main__":
    main()
