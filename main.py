import tls_client
import re
import json
from http.cookies import SimpleCookie
from urllib.parse import urlparse
from urllib.parse import quote
ses = tls_client.Session(client_identifier="chrome_120")


jsd_url = "https://fpfsso.b2clogin.com/cdn-cgi/challenge-platform/scripts/jsd/main.js"
ses.get("https://portugal.fpf.pt/")
r2 = ses.get("https://portugal.fpf.pt/AzureActions.aspx?action=register&lang=pt-PT")

location = r2.headers.get("Location")
print("Location header:", location)

if location:
    r3 = ses.get(location)
    response_text = r3.text
    set_cookie_headers = r3.headers.get_all("Set-Cookie") if hasattr(r3.headers, "get_all") else r3.headers.get("Set-Cookie")
    csrf_cookie_value = None
    if set_cookie_headers:
        cookies_list = set_cookie_headers if isinstance(set_cookie_headers, list) else [set_cookie_headers]
        for cookie_str in cookies_list:
            cookie = SimpleCookie()
            cookie.load(cookie_str)
            if "x-ms-cpim-csrf" in cookie:
                csrf_cookie_value = cookie["x-ms-cpim-csrf"].value
                break
    print("\nx-ms-cpim-csrf cookie value:", csrf_cookie_value)
    match = re.search(r'var SETTINGS = ({.*?});', response_text, re.DOTALL)
    if match:
        settings_json = match.group(1)
        try:
            settings = json.loads(settings_json)
            csrf = settings.get("csrf")
            transid = settings.get("transId")
            print("\nExtracted values:")
            print("csrf:", csrf)
            print("transId:", transid)
        except json.JSONDecodeError:
            print("\nError parsing SETTINGS JSON.")
            transid = None
    else:
        print("\nSETTINGS JSON not found in response.")
        transid = None

    if not transid:
        print("No transId found, cannot continue POST.")
    else:
        r_jsd = ses.get(jsd_url)
        print(f"GET {jsd_url} Status Code:", r_jsd.status_code)  
# FINAL REQUEST

        encoded_transid = quote(transid, safe='')

        post_url = (
    "https://fpfsso.b2clogin.com/fpfsso.onmicrosoft.com/b2c_1a_fpf_login_signup/"
    f"SelfAsserted?tx={encoded_transid}&p=b2c_1a_fpf_login_signup"
)

        parsed_location = urlparse(location)
        origin = f"{parsed_location.scheme}://{parsed_location.netloc}"

        headers = {
    "accept": "application/json, text/javascript, */*; q=0.01",
    "accept-language": "en-US,en;q=0.9",
    "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
    "sec-ch-ua": '"Not)A;Brand";v="8", "Chromium";v="138", "Google Chrome";v="138"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Windows"',
    "sec-fetch-dest": "empty",
    "sec-fetch-mode": "cors",
    "sec-fetch-site": "same-origin",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36",
    "x-requested-with": "XMLHttpRequest",
    "x-csrf-token": csrf_cookie_value,  # add this with your extracted token
}
        if csrf_cookie_value:
            headers["x-csrf-token"] = csrf_cookie_value
        else:
            print("Warning: No CSRF token available, POST may fail.")

        payload = {
            "email": "chorskanewaccd@gmail.com",
            "request_type": "RESPONSE"
        }

        r_post = ses.post(post_url, data=payload, headers=headers)

        print("\nPOST Request Status:", r_post.status_code)

        print("\nPOST Response Text:\n", r_post.text)

else:
    print("\nNo Location header to follow.")
