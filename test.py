import requests
import random
import string
import datetime
from html import escape

# -------------------------
# Configuration
# -------------------------
BASE_URL = "http://localhost:80"
REPORT_FILE = "api_test_report.html"

# -------------------------
# Globals for storing data
# -------------------------
TOKEN = None
USER = None
POST = None

# -------------------------
# Utility Functions
# -------------------------
def generate_random_string(length=8):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

def create_jwt_token(username, password):
    url = f"{BASE_URL}/token"
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    data = {"username": username, "password": password}
    response = requests.post(url, data=data, headers=headers)
    return response

def create_user(token, email, username, full_name, password):
    url = f"{BASE_URL}/users/"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    payload = {
        "email": email,
        "username": username,
        "full_name": full_name,
        "password": password,
        "disabled": False
    }
    response = requests.post(url, json=payload, headers=headers)
    return response

def get_all_users(token):
    url = f"{BASE_URL}/users/"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(url, headers=headers)
    return response

def get_single_user(token, user_id):
    url = f"{BASE_URL}/users/{user_id}"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(url, headers=headers)
    return response

def create_post(token, title, content):
    url = f"{BASE_URL}/posts/"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    payload = {"title": title, "content": content, "public": True}
    response = requests.post(url, json=payload, headers=headers)
    return response

def get_all_posts(token):
    url = f"{BASE_URL}/posts/"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(url, headers=headers)
    return response

def get_single_post(token, post_id):
    url = f"{BASE_URL}/posts/{post_id}"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(url, headers=headers)
    return response

# -------------------------
# Test Cases
# -------------------------
def run_tests():
    global TOKEN, USER, POST
    results = []

    # -----------------
    # Positive Cases
    # -----------------

    # 1. Validate Token Generation
    token_resp = create_jwt_token("daniel1", "password1")
    if token_resp.status_code == 200:
        TOKEN = token_resp.json().get("access_token")
        results.append(("Validate Token Generation", "PASS", token_resp.status_code, ""))
    else:
        results.append(("Validate Token Generation", "FAIL", token_resp.status_code, token_resp.text))

    # 2. Validate Create And Fetch User
    if TOKEN:
        email = "daniel123@gmail.com"
        username = "dany123"
        full_name = "daniel mapsanganhe"
        password = "password2"
        user_resp = create_user(TOKEN, email, username, full_name, password)
        if user_resp.status_code in [201, 409]:
            # fetch created user
            all_users_resp = get_all_users(TOKEN)
            users = all_users_resp.json()
            for u in users:
                if u["username"] == username:
                    USER = u
                    break
            results.append(("Validate Create And Fetch User", "PASS", user_resp.status_code, ""))
        else:
            results.append(("Validate Create And Fetch User", "FAIL", user_resp.status_code, user_resp.text))

    # 3. Validate Return All Users
    if TOKEN:
        all_users_resp = get_all_users(TOKEN)
        status = "PASS" if all_users_resp.status_code == 200 and len(all_users_resp.json()) > 0 else "FAIL"
        results.append(("Validate Return All Users", status, all_users_resp.status_code, all_users_resp.text))

    # 4. Validate Return Single User
    if TOKEN and USER:
        single_user_resp = get_single_user(TOKEN, USER['id'])
        status = "PASS" if single_user_resp.status_code == 200 and single_user_resp.json()['id'] == USER['id'] else "FAIL"
        results.append(("Validate Return Single User", status, single_user_resp.status_code, single_user_resp.text))

    # 5. Validate Create Post
    if TOKEN and USER:
        post_resp = create_post(TOKEN, "My Post", "This is content")
        if post_resp.status_code == 201:
            POST = post_resp.json()
            results.append(("Validate Create Post", "PASS", post_resp.status_code, ""))
        else:
            results.append(("Validate Create Post", "FAIL", post_resp.status_code, post_resp.text))

    # 6. Validate Return All Posts
    if TOKEN:
        posts_resp = get_all_posts(TOKEN)
        status = "PASS" if posts_resp.status_code == 200 and len(posts_resp.json()) > 0 else "FAIL"
        results.append(("Validate Return All Posts", status, posts_resp.status_code, posts_resp.text))

    # 7. Validate Return Single Post
    if TOKEN and POST:
        single_post_resp = get_single_post(TOKEN, POST['id'])
        status = "PASS" if single_post_resp.status_code == 200 and single_post_resp.json()['id'] == POST['id'] else "FAIL"
        results.append(("Validate Return Single Post", status, single_post_resp.status_code, single_post_resp.text))

    # -----------------
    # Negative Cases
    # -----------------

    # 8. Invalid Token Login
    rand_pass = generate_random_string()
    invalid_token_resp = create_jwt_token("daniel1", rand_pass)
    status = "PASS" if invalid_token_resp.status_code == 401 else "FAIL"
    results.append(("Invalid Token Login", status, invalid_token_resp.status_code, invalid_token_resp.text))

    # 9. Invalid User Input
    try:
        invalid_user_resp = create_user(TOKEN, 123, 456, 789, "pass")
        status = "FAIL"
    except Exception as e:
        status = "PASS"
        invalid_user_resp = str(e)
    results.append(("Invalid User Input", status, "N/A", str(invalid_user_resp)))

    # 10. Invalid Single User Lookup
    if TOKEN:
        invalid_user_lookup = get_single_user(TOKEN, 999999)
        status = "PASS" if invalid_user_lookup.status_code == 404 else "FAIL"
        results.append(("Invalid Single User Lookup", status, invalid_user_lookup.status_code, invalid_user_lookup.text))

    # 11. Invalid Post Lookup
    if TOKEN:
        invalid_post_lookup = get_single_post(TOKEN, 999999)
        status = "PASS" if invalid_post_lookup.status_code == 404 else "FAIL"
        results.append(("Invalid Post Lookup", status, invalid_post_lookup.status_code, invalid_post_lookup.text))

    return results



#Geracao do Reporte de Testes

def generate_html_report(results, start_time, end_time):
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    html = f"""
    <html>
    <head>
        <title>API Test Report</title>
        <style>
            body {{ font-family: Arial, sans-serif; }}
            table {{ border-collapse: collapse; width: 100%; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; }}
            th {{ background-color: #4CAF50; color: white; }}
            .PASS {{ background-color: #c8e6c9; }}
            .FAIL {{ background-color: #ffcdd2; }}
        </style>
    </head>
    <body>
        <h2>API Test Report</h2>
        <p><strong>Report Generated:</strong> {now}</p>
        <p><strong>Start Time:</strong> {start_time.strftime("%Y-%m-%d %H:%M:%S")}</p>
        <p><strong>End Time:</strong> {end_time.strftime("%Y-%m-%d %H:%M:%S")}</p>
        <table>
            <tr>
                <th>Test Case</th>
                <th>Status</th>
                <th>HTTP Code</th>
                <th>Response Snippet</th>
            </tr>
    """
    for test_name, status, code, response in results:
        html += f"<tr class='{status}'><td>{escape(test_name)}</td><td>{status}</td><td>{code}</td><td>{escape(str(response)[:200])}</td></tr>"
    html += """
        </table>
    </body>
    </html>
    """
    with open(REPORT_FILE, "w") as f:
        f.write(html)
    print(f"HTML report generated: {REPORT_FILE}")




if __name__ == "__main__":
    start_time = datetime.datetime.now() 
    results = run_tests()
    end_time = datetime.datetime.now()    
    generate_html_report(results, start_time, end_time)

