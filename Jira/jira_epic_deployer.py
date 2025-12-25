import requests
from requests.auth import HTTPBasicAuth
import json
import argparse
import sys

# --- ARGUMENT PARSING ---
parser = argparse.ArgumentParser(description="Jira Workflow Manager")
parser.add_argument("action", choices=["create", "modify"], help="Action to perform: create or modify")
parser.add_argument("--domain", required=True, help="Jira domain (e.g. company.atlassian.net)")
parser.add_argument("--email", required=True, help="Atlassian account email")
parser.add_argument("--token", required=True, help="Jira API Token")
parser.add_argument("--file", required=True, help="Path to the workflow JSON file")

args = parser.parse_args()

# --- CONNECTION SETUP ---
BASE_URL = f"https://{args.domain}/rest/api/3"
AUTH = HTTPBasicAuth(args.email, args.token)
HEADERS = {"Accept": "application/json", "Content-Type": "application/json"}

def get_workflow_entity_id(name):
    """Search for the workflow by name to get its internal entityId."""
    url = f"{BASE_URL}/workflow/search?workflowName={name}"
    response = requests.get(url, auth=AUTH, headers=HEADERS)
    if response.status_code == 200:
        values = response.json().get("values", [])
        if values:
            # Returns the entityId required for the PUT update call
            return values[0].get("id", {}).get("entityId")
    return None

def run():
    # Load JSON payload
    try:
        with open(args.file, 'r') as f:
            payload = json.load(f)
    except Exception as e:
        print(f"Error loading file: {e}")
        sys.exit(1)

    workflow_name = payload.get("name")

    if args.action == "create":
        print(f"🚀 Creating new workflow: {workflow_name}...")
        response = requests.post(f"{BASE_URL}/workflows", json=payload, auth=AUTH, headers=HEADERS)
        
    elif args.action == "modify":
        print(f"🔍 Searching for workflow ID for: {workflow_name}...")
        entity_id = get_workflow_entity_id(workflow_name)
        
        if not entity_id:
            print(f"❌ Error: Could not find workflow named '{workflow_name}' to modify.")
            sys.exit(1)
        
        # In API v3, the PUT payload usually requires the ID within the object
        payload["id"] = {"entityId": entity_id}
        print(f"🔄 Modifying workflow (ID: {entity_id})...")
        response = requests.put(f"{BASE_URL}/workflows", json=payload, auth=AUTH, headers=HEADERS)

    # Output Results
    if response.status_code in [200, 201]:
        print(f"✅ Success: Workflow {args.action}ed successfully.")
    else:
        print(f"❌ Failed: {response.status_code}")
        print(response.text)

if __name__ == "__main__":
    run()