import requests
import time
import re

okta_domain = "trial-5858032.okta.com"   # Replace with your Okta domain
api_token = "00IweiW_3hq3FoldAjX7K8u9SNQlqFc3KyazRL2VgZ"              # Replace with your API token

headers = {
    "Authorization": f"SSWS {api_token}",
    "Accept": "application/json"
}

def fetch_users(after=None):
    url = f"https://{okta_domain}/api/v1/users?limit=200"
    if after:
        url += f"&after={after}"
    
    response = requests.get(url, headers=headers)
    
    # Handle rate limiting (429 error)
    if response.status_code == 429:
        retry_after = int(response.headers.get('Retry-After', 10))
        print(f"Rate limit hit. Retrying after {retry_after} seconds.")
        time.sleep(retry_after)
        return fetch_users(after)
    
    # Handle unauthorized (401 error) — usually due to invalid API token or domain
    if response.status_code == 401:
        raise Exception("Authentication failed. Please check your API token and domain.")
    
    # Raise other HTTP errors
    response.raise_for_status()
    
    users = response.json()
    
    # Print basic user info
    for user in users:
        print(f"User ID: {user['id']}, Email: {user['profile']['login']}")
    
    # Handle pagination (next link)
    link_header = response.headers.get('link')
    if link_header:
        match = re.search(r'<([^>]+)>; rel="next"', link_header)
        if match:
            next_url = match.group(1)
            after_param = next_url.split('after=')[1].split('&')[0]
            fetch_users(after_param)

# Start fetching users
fetch_users()
